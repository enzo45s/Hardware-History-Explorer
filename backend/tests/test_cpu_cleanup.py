"""CPU correction must change SQL rows, not their frontend representation."""
import importlib
import pytest
from sqlalchemy import select, update, func
from app.main import SessionLocal, engine
from app.models import (Base, Computer, Manufacturer, Configuration, Specification,
    Source, spec_source, CatalogDirty, Release, Market)
from app.import_models import CatalogReconciliation
from app.catalog_store import refresh_pending
from app.cpu_names import normalize_cpu
from app import cpu_normalization as cpu


@pytest.fixture(autouse=True)
def no_seed(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'), 'seed', lambda db: None)


@pytest.mark.parametrize('before,model,details', [
    ('6510 - 1.02 NTSC, 0.985 PAL Mhz', '6510', [('Frequenze riportate', '1.02 NTSC, 0.985 PAL MHz')]),
    ('Zilog Z80 (Europa) / Z80 - Mhz', 'Zilog Z80', [('Contesto', 'Europa')]),
    ('NEC V20 / NEC V20H (8086 compatible)', 'NEC V20 / NEC V20H', [('Compatibilità', '8086 compatible')]),
    ('Zilog Z8001 / Z8001, 8086 on optional card', 'Zilog Z8001', [('Processore opzionale', '8086')]),
    ('Motorola MC6809 / 68B09 x 2', 'Motorola MC6809 / 68B09', [('Numero di processori', '2')]),
    ('Intel 8088 / Intel 8088 - 4.77', 'Intel 8088', [('Annotazioni', 'Valore aggiuntivo riportato: 4.77 (unità non indicata).')]),
    ('Z80A integrato nel Toshiba T7937/T7937A', 'Z80A', [('Integrazione', 'Toshiba T7937/T7937A')]),
    ('Sharp LH0080A (Z80A)', 'Sharp LH0080A', [('Altri identificativi', 'Z80A')]),
    ('MIPS R5000 (big)', 'MIPS R5000', [('Ordine dei byte', 'big-endian')]),
    ('DEC KA750, CPU a gate array', 'DEC KA750', [('Tecnologia', 'CPU a gate array')]),
    ('HP ibrido BPC/IOC/EMC/AEC', 'HP BPC / IOC / EMC / AEC', [('Tecnologia', 'Processore ibrido.')]),
    ('8510 - Z80 - 0.5', '8510 / Z80', [('Annotazioni', 'Valore aggiuntivo riportato: 0.5 (unità non indicata).')]),
    ('Intel i486DX2', 'Intel 80486DX2', []),
    ('Motorola MC68000 / 68000', 'Motorola MC68000', []),
    ('Zilog Z80 / Z80A', 'Zilog Z80 / Z80A', []),
    ('NEC V30 / 8086', 'NEC V30 / 8086', []),
    ('NEC μPD780C-1', 'NEC μPD780C-1', []),
    ('Intel 8086-2', 'Intel 8086-2', []),
    ('Hewlett-Packard HP-09825-67907', 'Hewlett-Packard HP-09825-67907', []),
    ('Intel Pentium MMX', 'Intel Pentium MMX', []),
])
def test_cpu_identities_and_context_are_lossless(before, model, details):
    parsed = normalize_cpu(before)
    assert not parsed.unresolved and parsed.model == model and list(parsed.details) == details
    replay = normalize_cpu(parsed.model)
    assert not replay.unresolved and replay.model == model and not replay.details


@pytest.mark.parametrize('value', ['Processore sconosciuto a 32 bit', 'Intel Pentium (variante sconosciuta)', 'Intel 8088 CPU', ''])
def test_unknown_assertions_remain_intact(value):
    p = normalize_cpu(value)
    assert p.unresolved and p.model == value


def sample(db):
    c = Computer(manufacturer=Manufacturer(name='Commodore'), model_name='64', description='Descrizione curata')
    cfg = Configuration(variant_name='Scheda tecnica')
    c.configurations.append(cfg)
    a = Source(title='Documento A', url='https://example.org/a')
    b = Source(title='Documento B', url='https://example.org/b')
    dirty = Specification(component_type='CPU', property_name='Modello', text_value='6510 - 1.02 NTSC, 0.985 PAL Mhz', sources=[a])
    correct = Specification(component_type='CPU', component_name='u7', property_name='Modello', text_value='MOS Technology 6510', sources=[b])
    clock = Specification(component_type='CPU', property_name='Frequenza', text_value='1.022727 MHz (Japan) / 0.985248 MHz', sources=[b])
    cfg.specifications = [dirty, correct, clock, Specification(component_type='RAM', property_name='Capacità', numeric_value=64, unit='KiB')]
    c.releases.append(Release(market=Market(name='Europa'), price=399, currency='GBP'))
    db.add(c); db.commit()
    return c, dirty, correct, clock


def tables(db):
    return {t.name: sorted((repr(tuple(row)) for row in db.execute(select(t)))) for t in Base.metadata.sorted_tables}


@pytest.mark.parametrize('physical', [False, True])
def test_raw_sql_change_source_statuses_scopes_api_and_idempotence(client, physical):
    with SessionLocal() as db:
        c, dirty, correct, clock = sample(db)
        cid, sid, clockid = c.id, dirty.id, clock.id
        db.execute(update(spec_source).where(spec_source.c.target_id == sid).values(verification_status='verified', evidence='Approvazione originale'))
        if physical:
            db.add(CatalogReconciliation(entity='physical_cleanup', source_id=0, target_id=0, note='Test', snapshot={}))
        db.commit()
        before = tables(db)
        report = cpu.plan(db)
        assert report['changed'] == 1 and not report['unresolved'] and tables(db) == before
        # End the read transaction before SQLite's BEGIN IMMEDIATE.
        db.rollback()
        result = cpu.apply(db); db.expire_all()
        assert result['changed'] == 1
        s = db.get(Specification, sid)
        assert s.text_value == 'MOS Technology 6510' and s.unit is None
        assert db.get(Specification, clockid).text_value == '1.022727 MHz (Japan) / 0.985248 MHz'
        assert db.get(Computer, cid).description == 'Descrizione curata'
        assert db.get(Computer, cid).releases[0].price == 399
        original_link = db.execute(select(spec_source).where(spec_source.c.target_id == sid, spec_source.c.source_id == dirty.sources[0].id)).one()
        assert original_link.verification_status == 'verified' and original_link.evidence == 'Approvazione originale'
        extra = db.scalar(select(Specification).where(Specification.property_name == 'Frequenze riportate'))
        assert extra.configuration_id == s.configuration_id and extra.component_name is None
        assert extra.text_value == '1.02 NTSC, 0.985 PAL MHz'
        assert {r.verification_status for r in db.execute(select(spec_source).where(spec_source.c.target_id == extra.id))} == {'pending'}
        assert db.scalar(select(func.count()).select_from(Source)) == 2
        audit = db.scalar(select(CatalogReconciliation).where(CatalogReconciliation.entity == 'cpu_cleanup'))
        assert audit.snapshot['originals'][0]['text_value'].startswith('6510 - ')
        before = tables(db); db.rollback()
        assert cpu.apply(db)['changed'] == 0
        assert tables(db) == before
    payload = client.get(f'/api/computers/{cid}').json()
    models = [s for cfg in payload['configurations'] for s in cfg['specifications'] if s['component_type'] == 'CPU' and s['property_name'] == 'Modello']
    assert models and all(s['text_value'] == 'MOS Technology 6510' for s in models)


def test_database_maintenance_after_activation_and_new_import(client):
    with SessionLocal() as db:
        c, dirty, correct, clock = sample(db)
        assert not cpu.enabled(db)
        refresh_pending(db)
        assert db.get(Specification, dirty.id).text_value.startswith('6510 - ')
        db.rollback(); cpu.apply(db)
        # Simulates an import/edit/external SQL update, not a display function.
        db.execute(update(Specification).where(Specification.id == dirty.id).values(text_value='6510 - 1.02 NTSC, 0.985 PAL Mhz'))
        db.commit()
        assert db.scalar(select(CatalogDirty.computer_id)) == c.id
        refresh_pending(db)
        db.expire_all()
        assert db.get(Specification, dirty.id).text_value == 'MOS Technology 6510'
        assert db.scalar(select(func.count()).select_from(Specification).where(Specification.property_name == 'Frequenze riportate')) == 1


def test_variants_ambiguous_brand_unknown_text_and_qualified_role(client):
    with SessionLocal() as db:
        c, dirty, correct, clock = sample(db)
        cfg = Configuration(variant_name='Variante distinta', specifications=[
            Specification(component_type='CPU', property_name='Modello', text_value='6510'),
            Specification(component_type='CPU', property_name='Modello (CPU 8 bit)', component_name='CPU 8 bit', text_value='Z80A integrato nel Toshiba T7937A'),
            Specification(component_type='CPU', property_name='Modello', text_value='Intel 8086'),
            Specification(component_type='CPU', property_name='Modello', text_value='NEC 8086'),
            Specification(component_type='CPU', property_name='Modello', text_value='8086'),
            Specification(component_type='CPU', property_name='Modello', text_value='Processore sconosciuto a 32 bit')])
        c.configurations.append(cfg); db.commit(); ids = [s.id for s in cfg.specifications]
        r = cpu.apply(db); db.expire_all()
        assert len(r['unresolved']) == 1
        assert db.get(Specification, ids[0]).text_value == '6510'  # no cross-configuration manufacturer inference
        assert db.get(Specification, ids[4]).text_value == '8086'  # ambiguous second sources
        assert db.get(Specification, ids[5]).text_value == 'Processore sconosciuto a 32 bit'
        s = db.get(Specification, ids[1]); assert s.text_value == 'Z80A'
        extra = db.scalar(select(Specification).where(Specification.property_name == 'Integrazione (CPU 8 bit)'))
        assert extra.configuration_id == cfg.id and extra.component_name == 'CPU 8 bit'
        assert len(db.get(Computer, c.id).configurations) == 2


def test_apply_rolls_back_everything_on_failure(client, monkeypatch):
    with SessionLocal() as db:
        sample(db); refresh_pending(db); before = tables(db); db.rollback()
        def fail(*args, **kwargs):
            raise RuntimeError('interrupted')
        monkeypatch.setattr('app.catalog_store.refresh_pending', fail)
        with pytest.raises(RuntimeError, match='interrupted'):
            cpu.apply(db)
        assert tables(db) == before and not cpu.enabled(db)


def test_clean_archive_activation_and_later_import_with_legacy_labels(client):
    with SessionLocal() as db:
        c, dirty, correct, clock = sample(db)
        dirty.text_value = 'MOS Technology 6510'; db.commit()
        assert not cpu.enabled(db)
        result = cpu.apply(db)
        assert result['changed'] == result['added_specifications'] == 0 and cpu.enabled(db)
        spec = Specification(component_type='Processor', property_name='model',
            text_value='Intel 8088 / 8088 - 4.77 MHz', sources=[Source(title='Nuovo manuale', url='https://example.org/new')])
        c.configurations[0].specifications.append(spec); db.commit(); sid = spec.id
        refresh_pending(db); db.expire_all()
        assert db.get(Specification, sid).text_value == 'Intel 8088'
        assert db.scalar(select(Specification).where(Specification.property_name == 'Frequenze riportate')).text_value == '4.77 MHz'
