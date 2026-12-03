import importlib
import json
from copy import deepcopy
from datetime import date
import pytest
from sqlalchemy import select,func,update
from app.main import SessionLocal
from app.models import Computer,Manufacturer,Configuration,Specification,Source,ComputerImage,Release,Market,spec_source
from app.import_models import ImportClaim,ImportJob,CatalogReconciliation
from app.importing import catalog_completion as supplement

@pytest.fixture(autouse=True)
def no_seed(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)


def package(tmp_path,*names):
    data,_=supplement.load();data['records']=[r for r in data['records'] if r['model_name'] in names]
    keys={(r['manufacturer'],r['model_name']) for r in data['records']}
    for key in ('corrections','chronology'):data[key]=[r for r in data[key] if (r['manufacturer'],r['model_name']) in keys]
    path=tmp_path/'package.json';path.write_text(json.dumps(data));return path


def card(db,name,maker='Olivetti',**kw):
    m=db.scalar(select(Manufacturer).where(Manufacturer.name==maker)) or Manufacturer(name=maker)
    c=Computer(manufacturer=m,model_name=name,configurations=[Configuration(variant_name='Scheda tecnica')],**kw)
    db.add(c);db.flush();return c


def test_scope_sources_and_separate_memory():
    data,checksum=supplement.load();assert len(checksum)==64 and len(data['records'])==26
    assert not data['new_models'] and not data['photos'] and not data['renames']
    assert len(data['research']['reviewed_models'])==88
    models={r['model_name']:r for r in data['records']}
    def specs(n):return models[n]['configurations'][0]['specifications']
    assert next(s['numeric_value'] for s in specs('Executive') if s['component_type']=='RAM')==124
    assert next(s['numeric_value'] for s in specs('Executive') if s['property_name']=='Memoria caratteri')==4
    assert not any(s['component_type']=='RAM' for s in specs('Altair 8800bt'))
    assert all(s.get('source',{}).get('url') and s.get('evidence') for r in data['records'] for s in r['configurations'][0]['specifications'])
    assert not any(r['model_name']=='Echos P75' for r in data['chronology'])


def test_existing_only_sourced_import_preserves_prices_images_text_and_replay(client,tmp_path,monkeypatch):
    monkeypatch.setattr('httpx.get',lambda *a,**kw:pytest.fail('Unexpected network request'))
    path=package(tmp_path,'A12','Philos 33')
    with SessionLocal() as db:
        c=card(db,'A12',description='Descrizione scritta dal curatore')
        c.images.append(ComputerImage(remote_url='https://example.org/manual.jpg',is_primary=True))
        c.releases.append(Release(market=Market(name='Europa'),price=100,currency='GBP',release_date=date(1991,1,1),release_precision='year'))
        db.commit();cid=c.id;image=c.images[0].id;rid=c.releases[0].id
        assert supplement.preview(db,path)['existing_models']==1
        assert db.scalar(select(func.count()).select_from(ImportJob))==0
        result=supplement.apply(db,path);db.expire_all();c=db.get(Computer,cid)
        assert result['created']==0 and result['updated']==1 and result['specifications_added']>=10
        assert c.description=='Descrizione scritta dal curatore' and c.images[0].id==image
        assert c.releases[0].id==rid and c.releases[0].price==100
        assert all(s.sources for s in c.configurations[0].specifications)
        assert not db.scalar(select(ImportClaim.id).where(ImportClaim.status=='verified'))
        n=db.scalar(select(func.count()).select_from(Specification));jobs=db.scalar(select(func.count()).select_from(ImportJob))
        assert supplement.apply(db,path)['already_applied']
        assert db.scalar(select(func.count()).select_from(Specification))==n
        assert db.scalar(select(func.count()).select_from(ImportJob))==jobs
        db.delete(c);db.commit();assert supplement.apply(db,path)['already_applied']
        assert db.scalar(select(func.count()).select_from(Computer))==0


@pytest.mark.parametrize('protected',[False,True])
def test_exact_680_word_correction_protects_verified_manual_values(client,tmp_path,protected):
    path=package(tmp_path,'Altair 680b');data,_=supplement.load(path)
    rule=next(r for r in data['corrections'] if r.get('original_source_urls'))
    with SessionLocal() as db:
        c=card(db,'Altair 680b','MITS');old=Specification(**rule['before'],sources=[Source(title='Original RAM',url=rule['original_source_urls'][0])]);c.configurations[0].specifications.append(old)
        db.commit();sid=old.id
        if protected:
            db.execute(update(spec_source).where(spec_source.c.target_id==sid).values(verification_status='verified'));db.commit()
        report=supplement.apply(db,path);db.expire_all();old=db.get(Specification,sid)
        if protected:
            assert old.text_value==rule['before']['text_value'] and report['protected']
        else:
            assert (old.numeric_value,old.unit,old.text_value)==(1,'KB',None)
            assert old.sources[0].url==rule['source']['url']
        assert len([s for s in c.configurations[0].specifications if s.component_type=='RAM' and s.property_name=='Capacità'])==1


def test_variant_ram_is_not_inherited_and_failed_import_rolls_back(client,tmp_path,monkeypatch):
    path=package(tmp_path,'A12')
    with SessionLocal() as db:
        c=card(db,'A12');c.configurations[0].variant_name='Configurazione curata';c.configurations[0].specifications=[Specification(component_type='RAM',property_name='Capacità',numeric_value=8,unit='MB')]
        c.configurations.append(Configuration(variant_name='Altra configurazione'));db.commit();cid=c.id
        r=supplement.apply(db,path);db.expire_all()
        assert any(x['property']=='Capacità' for x in r['conflicts'])
        capacities=[s.numeric_value for cfg in db.get(Computer,cid).configurations for s in cfg.specifications if s.component_type=='RAM' and s.property_name=='Capacità']
        assert capacities==[8]
    # Different package checksum to force an attempted transaction on another card.
    data=json.loads(path.read_text());data['version']+='-rollback';path.write_text(json.dumps(data))
    def fail(*a,**kw):raise RuntimeError('interrupted')
    monkeypatch.setattr(supplement.chronology,'apply',fail)
    with SessionLocal() as db:
        before=db.scalar(select(func.count()).select_from(ImportJob))
        with pytest.raises(RuntimeError,match='interrupted'):supplement.apply(db,path)
        assert db.scalar(select(func.count()).select_from(ImportJob))==before
