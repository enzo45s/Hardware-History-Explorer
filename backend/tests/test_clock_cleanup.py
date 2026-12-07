"""One physical CPU clock, traceable selection, no frontend data patches."""
import importlib
import json
import pytest
from sqlalchemy import select, update
from app.main import SessionLocal
from app.models import Base, Computer, Manufacturer, Configuration, Specification, Source, spec_source
from app.import_models import CatalogReconciliation, ImportClaim, ImportJob, ImportRow
from app.catalog_store import refresh_pending
from app.catalog_cleanup import redirect, physical_mode
from app.clock_values import clocks
from app import clock_normalization as cleanup


@pytest.fixture(autouse=True)
def no_seed(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)


@pytest.mark.parametrize('text,unit,values',[
    ('4 MHz / 3.3 MHz',None,[4,3.3]),
    ('1.02 NTSC, 0.985 PAL MHz',None,[1.02,0.985]),
    ('1.79 (NTSC) 1.77 (PAL) MHz',None,[1.79,1.77]),
    ('33 / 16 / 11 / 8 MHz',None,[33,16,11,8]),
    ('20 o 25 MHz',None,[20,25]),
    ('4,77 - 7,37 MHz',None,[4.77,7.37]),
    ('1 GHz / 500 MHz',None,[1000,500]),
    ('4 / 8','MHz',[4,8]),
    ('4 / 8',None,[]),
    ('1 mHz',None,[]),
    ('1e3 MHz',None,[]),
    ('-4 MHz / 8 MHz',None,[]),
])
def test_clock_lists_do_not_invent_units(text,unit,values):
    assert [c.mhz for c in clocks(None,text,unit)]==values


def sample(db,*,variants=False):
    c=Computer(manufacturer=Manufacturer(name='Commodore'),model_name='C64',description='Testo curato')
    source=Source(title='Manuale PAL e NTSC',url='https://example.org/manual')
    cfg=Configuration(variant_name='Base 6510' if variants else 'Scheda tecnica',specifications=[
        Specification(component_type='CPU',component_name='u7',property_name='Modello',text_value='MOS Technology 6510'),
        Specification(component_type='CPU',component_name='u7',property_name='Frequenza',text_value='0.985248 MHz (PAL) / 1.022727 MHz (NTSC)',sources=[source]),
        Specification(component_type='CPU',property_name='Frequenza riportata',text_value='1.02 NTSC, 0.985 PAL MHz',sources=[source]),
        Specification(component_type='RAM',property_name='Capacità',numeric_value=64,unit='KiB'),
        Specification(component_type='Video',property_name='Frequenza di aggiornamento',numeric_value=50,unit='Hz'),
        Specification(component_type='CPU',property_name='Clock esterno',numeric_value=14,unit='MHz')])
    c.configurations.append(cfg)
    if variants:
        c.configurations.append(Configuration(variant_name='Altra CPU',specifications=[
            Specification(component_type='CPU',property_name='Frequenza',numeric_value=2,unit='MHz')]))
    db.add(c);db.commit();return c,cfg


def tables(db):
    return {t.name:sorted(repr(tuple(r)) for r in db.execute(select(t))) for t in Base.metadata.sorted_tables}


@pytest.mark.parametrize('physical',[False,True])
def test_preview_real_sql_single_clock_sources_rollback_and_replay(client,physical):
    with SessionLocal() as db:
        c,cfg=sample(db,variants=True);cid=c.id;cfgid=cfg.id;sid=cfg.specifications[1].id;old=cfg.specifications[2].id
        if physical:
            for config in c.configurations:
                config.catalog_details={'catalog_clean':True,'display_name':config.variant_name,'configuration_ids':[config.id]}
                for spec in config.specifications:
                    spec.catalog_details={'clean':True}
                    if spec.component_type=='RAM':
                        spec.catalog_details.update(metric='ram.capacity',resolution_state='reported',notes=[])
            db.add(CatalogReconciliation(entity='physical_cleanup',source_id=0,target_id=0,note='Test',snapshot={}))
            db.commit()
        before=tables(db);r=cleanup.plan(db)
        assert r['changed']==1 and r['removed']==1 and not r['unresolved'] and tables(db)==before
        db.rollback();r=cleanup.apply(db);db.expire_all()
        target=db.get(Specification,sid)
        assert target.numeric_value==1.022727 and target.text_value is None and target.unit=='MHz'
        assert db.get(Specification,old) is None
        assert redirect(db,c.id,'Specification',old)==sid
        assert physical_mode(db)==physical
        assert len(db.get(Computer,c.id).configurations)==2
        assert db.get(Computer,c.id).description=='Testo curato'
        assert db.scalar(select(Specification).where(Specification.component_type=='Video')).numeric_value==50
        assert db.scalar(select(Specification).where(Specification.property_name=='Clock esterno')).numeric_value==14
        audit=db.scalar(select(CatalogReconciliation).where(CatalogReconciliation.entity=='clock_cleanup'))
        assert any(s['id']==old for s in audit.snapshot['computers'][0]['original']['specifications'])
        before=tables(db);db.rollback();assert cleanup.apply(db)['changed']==0 and tables(db)==before
    card=client.get(f'/api/computers/{cid}').json()
    primary=[s for cfg in card['configurations'] if cfg['id']==cfgid for s in cfg['specifications'] if s['property_name']=='Frequenza']
    assert len(primary)==1 and primary[0]['numeric_value']==1.022727


def test_sources_are_matched_to_values_not_to_the_entire_merged_text(client):
    with SessionLocal() as db:
        c,cfg=sample(db);target=cfg.specifications[1]
        ntsc=Source(title='Manuale NTSC USA',url='https://example.org/ntsc')
        pal=Source(title='Manuale PAL',url='https://example.org/pal')
        target.sources=[ntsc,pal]
        # Reverse order: first value is PAL even though the row cites NTSC too.
        job=ImportJob(provider='manual',filename='test',format='json',checksum='a',raw_payload='{}')
        db.add(job);db.flush();row=ImportRow(job_id=job.id,position=0,raw={});db.add(row);db.flush()
        for source,value in [(ntsc,1.022727),(pal,0.985248)]:
            db.add(ImportClaim(row_id=row.id,computer_id=c.id,source_id=source.id,entity='Specification',target_id=target.id,
                field='quantity',value={'numeric_value':value,'unit':'MHz'},previous={},status='pending'))
        db.commit();sid=target.id;ntscid=ntsc.id;palid=pal.id
        cleanup.apply(db);db.expire_all()
        assert db.get(Specification,sid).numeric_value==1.022727
        links=list(db.execute(select(spec_source).where(spec_source.c.target_id==sid)))
        assert ntscid in {r.source_id for r in links} and palid not in {r.source_id for r in links}
        assert all(r.verification_status=='pending' for r in links)


def test_future_imports_are_physically_normalized_and_claim_ids_redirected(client):
    with SessionLocal() as db:
        c,cfg=sample(db);sid=cfg.specifications[1].id;cleanup.apply(db)
        # New import adds alternative clocks after the operator's selection.
        added=Specification(component_type='CPU',property_name='Frequenze selezionabili',text_value='0.985248 / 1.022727 MHz')
        cfg.specifications.append(added);db.commit();old=added.id
        refresh_pending(db);db.expire_all()
        assert db.get(Specification,old) is None and db.get(Specification,sid).numeric_value==1.022727
        assert redirect(db,c.id,'Specification',old)==sid
        # An explicit edit to the surviving scalar remains the operator's value.
        db.execute(update(Specification).where(Specification.id==sid).values(numeric_value=1.1));db.commit()
        refresh_pending(db);db.expire_all();assert db.get(Specification,sid).numeric_value==1.1


def test_separate_processors_and_qualified_clocks_are_preserved(client):
    with SessionLocal() as db:
        c,cfg=sample(db);cfg.specifications.clear()
        for role,clock in [('master',4),('slave',2)]:
            cfg.specifications.append(Specification(component_type='CPU',component_name=role,property_name='Frequenza',numeric_value=clock,unit='MHz'))
        cfg.specifications.append(Specification(component_type='CPU',property_name='Frequenza (CPU 8 bit)',text_value='4 / 2 MHz'))
        db.commit();cleanup.apply(db);db.expire_all()
        assert len(cfg.specifications)==3
        assert {(s.component_name,s.numeric_value) for s in cfg.specifications if s.property_name=='Frequenza'}=={('master',4),('slave',2)}
        assert next(s for s in cfg.specifications if s.property_name=='Frequenza (cpu 8 bit)').numeric_value==4


def test_missing_units_remain_unresolved_and_apply_is_atomic(client,monkeypatch):
    with SessionLocal() as db:
        c,cfg=sample(db)
        cfg.specifications.append(Specification(component_type='CPU',property_name='Frequenza (coprocessore)',text_value='4 / 8'))
        db.commit();assert cleanup.plan(db)['unresolved']
        before=tables(db);db.rollback()
        def fail(*args,**kwargs):raise RuntimeError('interrupted')
        monkeypatch.setattr('app.catalog_store.refresh_pending',fail)
        with pytest.raises(RuntimeError,match='interrupted'):cleanup.apply(db)
        assert tables(db)==before and not cleanup.enabled(db)


def test_unreadable_alternative_never_disappears_when_another_clock_is_numeric(client):
    with SessionLocal() as db:
        c,cfg=sample(db)
        unknown=Specification(component_type='CPU',property_name='Frequenza',text_value='4 / 8')
        cfg.specifications.append(unknown);db.commit();sid=unknown.id
        result=cleanup.apply(db)
        assert result['changed']==0 and result['unresolved']
        assert db.get(Specification,sid).text_value=='4 / 8'
