"""Native Sakhr enrichment: evidence, curator decisions and transactional safety."""
import importlib
import json
from copy import deepcopy
import pytest
from sqlalchemy import select,func,update
from app.main import SessionLocal
from app.models import Computer,Manufacturer,Configuration,Specification,ComputerImage,Source,Release,Market,spec_source
from app.import_models import ImportJob,ImportClaim,CatalogReconciliation
from app.importing import sakhr_research as research
from app.importing.catalog_aliases import remember
from app.source_policy import is_internal_source

@pytest.fixture(autouse=True)
def no_seed(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)

def count(db,cls):return db.scalar(select(func.count()).select_from(cls))

def card(db,name,description=None):
    maker=db.scalar(select(Manufacturer).where(Manufacturer.name=='Sakhr'))
    c=Computer(manufacturer=maker or Manufacturer(name='Sakhr'),model_name=name,description=description,
               configurations=[Configuration(variant_name='Scheda tecnica')])
    db.add(c);db.flush();return c


def test_scope_sources_photos_memory_and_variant_evidence():
    data,checksum=research.load();assert len(data['records'])==10 and len(checksum)==64
    assert len(data['photos'])==10 and len(data['corrections'])==30
    rows={r['model_name']:r for r in data['records']}
    specs=lambda name:rows[name]['configurations'][0]['specifications']
    ram=lambda name:next(s for s in specs(name) if s['component_type']=='RAM' and s['property_name']=='Capacità')['numeric_value']
    assert ram('AX-150')==64 and ram('AX-350 II')==128 and ram('AX-500')==256
    assert not any(s['property_name']=='Frequenza' for r in rows.values() for s in r['configurations'][0]['specifications'])
    assert next(s for s in specs('AX-370') if s['property_name']=='Controller')['text_value']=='Yamaha V9958'
    assert next(s for s in specs('AX-350 II F') if s['property_name']=='Disposizione')['text_value']=='AZERTY/arabo'
    assert 'esemplare AX-200M' in data['photos']['Sakhr|AX-200'][0]['caption']
    assert data['photos']['Sakhr|AX-350 II'][0]['image_url']!=data['photos']['Sakhr|AX-350 II F'][0]['image_url']


def test_preview_and_empty_archive_never_create_models(client):
    with SessionLocal() as db:
        assert research.preview(db)['existing_models']==0
        assert research.apply(db)['created']==0
        for cls in [Computer,Manufacturer,Source,ImportJob]:assert count(db,cls)==0


def test_apply_all_native_photos_ram_sources_and_repeat(client,monkeypatch):
    monkeypatch.setattr('httpx.get',lambda *a,**k:pytest.fail('Unexpected network request'))
    with SessionLocal() as db:
        for name in research.MODELS:card(db,name,name+' è un home computer di Sakhr. Le configurazioni censite riportano Zilog Z80.')
        db.commit();ids={c.model_name:c.id for c in db.scalars(select(Computer))}
        result=research.apply(db);db.expire_all()
        assert result['updated']==10 and result['created']==0 and result['photographs_added']==10
        assert result['descriptions_updated']==6 and result['specifications_added']==130
        assert count(db,Computer)==10 and count(db,Configuration)==10
        assert not db.scalar(select(ImportClaim.id).where(ImportClaim.status=='verified'))
        for c in db.scalars(select(Computer)):
            assert c.id==ids[c.model_name] and c.images[0].is_primary
            assert all(s.sources for s in c.configurations[0].specifications)
            assert all(not is_internal_source(s) for s in c.sources)
        assert research.apply(db)['already_applied'] and count(db,ImportJob)==1
        db.delete(db.get(Computer,ids['AX-170']));db.commit()
        assert research.apply(db)['already_applied'] and count(db,Computer)==9
    listing=client.get('/api/computers',params={'q':'AX-500'}).json()
    detail=client.get('/api/computers/'+str(ids['AX-500'])).json()
    assert listing['total']==1 and detail['images'] and detail['configurations']


def test_curated_text_price_ram_photos_and_source_reuse(client):
    with SessionLocal() as db:
        c=card(db,'AX-500','Storia scritta dal curatore');c.configurations[0].specifications.append(
            Specification(component_type='RAM',property_name='Capacità',numeric_value=512,unit='KB',sources=[Source(title='Manuale',url='https://example.org/manual')]))
        c.images.append(ComputerImage(remote_url='https://example.org/cover.jpg',is_primary=True))
        c.releases.append(Release(market=Market(name='Medio Oriente'),price=100,currency='USD'))
        root=next(r for r in research.load()[0]['records'] if r['model_name']=='AX-500')['source']
        original=Source(title='Fonte già curata',url=root['url']);c.sources.append(original);db.commit();cid=c.id;sid=original.id
        result=research.apply(db);db.expire_all();c=db.get(Computer,cid)
        assert c.description=='Storia scritta dal curatore' and c.releases[0].price==100
        assert next(s for s in c.configurations[0].specifications if s.component_type=='RAM' and s.property_name=='Capacità').numeric_value==512
        assert next(i for i in c.images if i.is_primary).remote_url=='https://example.org/cover.jpg'
        assert count(db,Source)==3 and sid in {s.id for s in c.sources} and result['conflicts']


@pytest.mark.parametrize('protection',['legacy','verified','manual','edited_legacy'])
def test_exact_legacy_retirement_preserves_verified_and_edited_values(client,protection):
    rule=next(r for r in research.load()[0]['corrections'] if r['model_name']=='AX-150' and r['after'] is None)
    with SessionLocal() as db:
        c=card(db,'AX-150');s=Specification(**rule['before'],sources=[Source(title='MAME legacy' if protection!='manual' else 'Manuale del curatore')]);c.configurations[0].specifications.append(s);db.commit();sid=s.id
        if protection=='verified':db.execute(update(spec_source).where(spec_source.c.target_id==sid).values(verification_status='verified'));db.commit()
        if protection=='edited_legacy':s.text_value='Quantità modificata a mano';db.commit()
        result=research.apply(db);db.expire_all()
        remaining=[s for cfg in db.get(Computer,c.id).configurations for s in cfg.specifications
                   if s.component_type=='Video' and s.property_name=='Risoluzione']
        assert bool(remaining)==(protection!='legacy')
        if remaining: assert remaining[0].text_value==('Quantità modificata a mano' if protection=='edited_legacy' else rule['before']['text_value'])
        assert result['specifications_retired']==(1 if protection=='legacy' else 0)


def test_aliases_ambiguities_and_substantive_configurations(client):
    with SessionLocal() as db:
        aliased=card(db,'AX-150');remember(db,aliased,aliased.id);aliased.model_name='Nome curato'
        for _ in range(2):card(db,'AX-170')
        multiple=card(db,'AX-500');multiple.configurations.append(Configuration(variant_name='Espansa'));db.commit()
        result=research.apply(db)
        assert result['updated']==1 and count(db,Computer)==4
        assert aliased.model_name=='Nome curato' and len(multiple.configurations)==2
        assert any(s['model_name']=='AX-170' for s in result['skipped'])


@pytest.mark.parametrize('point',['stage','refresh_pending'])
def test_failure_is_atomic(client,monkeypatch,point):
    def fail(*a,**k):raise RuntimeError('synthetic failure')
    if point=='stage':monkeypatch.setattr('app.importing.catalog_research.stage',fail)
    else:monkeypatch.setattr('app.catalog_store.refresh_pending',fail)
    with SessionLocal() as db:
        card(db,'AX-150');db.commit()
        with pytest.raises(RuntimeError):research.apply(db)
        assert count(db,Computer)==1
        for cls in [Specification,Source,ComputerImage,ImportJob,CatalogReconciliation]:assert count(db,cls)==0


def test_out_of_scope_package_rejected_before_writes(tmp_path,client):
    data,_=research.load();data=deepcopy(data);data['new_models']=['AX-100']
    path=tmp_path/'bad.json';path.write_text(json.dumps(data))
    with SessionLocal() as db:
        with pytest.raises(ValueError):research.apply(db,path)
        assert count(db,Computer)==0 and count(db,Source)==0
