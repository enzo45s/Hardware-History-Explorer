"""Exact photo repairs, offline operation, curator protection and atomic writes."""
import importlib
import json
from datetime import date
import pytest
from sqlalchemy import select,func
from app.main import SessionLocal
from app.models import Computer,Manufacturer,ComputerImage,Source,Configuration,Specification,Release,Market
from app.import_models import CatalogReconciliation,ImportJob
from app.importing import olivetti_victor_photos as photos

@pytest.fixture(autouse=True)
def no_seed(monkeypatch):monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)

def count(db,model):return db.scalar(select(func.count()).select_from(model))

def package(tmp_path,names):
    data,_=photos.load();data['records']=[r for r in data['records'] if r['model_name'] in names]
    path=tmp_path/'photos.json';path.write_text(json.dumps(data));return path,data

def card(db,row,wrong=False):
    maker=db.scalar(select(Manufacturer).where(Manufacturer.name==row['manufacturer'])) or Manufacturer(name=row['manufacturer'])
    c=Computer(manufacturer=maker,model_name=row['model_name'],description='Testo curato',configurations=[Configuration(variant_name='Scheda tecnica',specifications=[Specification(component_type='RAM',property_name='Capacità',numeric_value=64,unit='KB')])])
    if wrong:c.images=[ComputerImage(**r['expected']) for r in row.get('retire_images',[])]
    db.add(c);db.flush();return c


def test_scope_individual_models_roles_and_retirements():
    data,checksum=photos.load();assert len(data['records'])==50 and len(checksum)==64
    records={r['model_name']:r for r in data['records']};requested={'HC-5','HC-6','HC-7','HC-80','HC-90','HC-95','VPC II'}
    assert {r['model_name'] for r in data['records'] if r['manufacturer']=='Victor'}==requested
    assert all(records[n]['photo']['image_url'].startswith('https://www.msx.org/wiki/images/') for n in requested-{'VPC II'})
    assert '/s/sirius/victor_vpcii.jpg' in records['VPC II']['photo']['image_url']
    assert sum(len(r.get('retire_images',[])) for r in records.values())==9
    assert records['Philos 11']['match_kind']=='family_context' and records['Olivetti L1 M44']['photo'] is None
    assert 'depliant' in records['PCS 42']['photo']['caption']
    assert all(r.get('family_note') for r in records.values() if r.get('match_kind')=='family_context')


def test_empty_database_never_creates_anything(client):
    with SessionLocal() as db:
        assert photos.preview(db)['images_to_add']==0 and photos.apply(db)['created_computers']==0
        for cls in [Computer,Source,ImportJob,CatalogReconciliation]:assert count(db,cls)==0


def test_all_cards_repair_fill_history_identity_and_repeat(client,monkeypatch):
    monkeypatch.setattr('urllib.request.urlopen',lambda *a,**k:pytest.fail('Unexpected network request'))
    data,_=photos.load()
    with SessionLocal() as db:
        for row in data['records']:card(db,row,wrong=True)
        db.commit();before={c.id:(c.model_name,c.manufacturer_id,c.description,[(s.id,s.numeric_value,s.unit) for cfg in c.configurations for s in cfg.specifications]) for c in db.scalars(select(Computer))}
        result=photos.apply(db);db.expire_all();assert result['images_added']==49 and result['incorrect_images_retired']==9
        assert count(db,Computer)==50 and count(db,ComputerImage)==49
        for c in db.scalars(select(Computer)):
            assert (c.model_name,c.manufacturer_id,c.description,[(s.id,s.numeric_value,s.unit) for cfg in c.configurations for s in cfg.specifications])==before[c.id]
            assert bool(c.images)==(c.model_name!='Olivetti L1 M44')
            if c.images:assert c.images[0].is_primary and c.sources
        audit=db.scalar(select(CatalogReconciliation).where(CatalogReconciliation.entity==photos.ENTITY))
        assert any(change['before']['images'] for change in audit.snapshot['changes'])
        assert photos.apply(db)['already_applied'] and count(db,ImportJob)==1
        c=db.scalar(select(Computer).where(Computer.model_name=='HC-5'));db.delete(c);db.commit()
        assert photos.apply(db)['already_applied'] and count(db,Computer)==49
    result=client.get('/api/computers',params={'q':'VPC II'}).json();assert result['total']==1 and result['items'][0]['image_url']


def test_prices_dates_and_additional_manual_image_survive(client,tmp_path):
    path,data=package(tmp_path,{'HC-5'});row=data['records'][0]
    with SessionLocal() as db:
        c=card(db,row,True);manual=ComputerImage(remote_url='https://example.org/manual.jpg',caption='Foto curata',is_primary=False,display_order=1);c.images.append(manual)
        rel=Release(market=Market(name='Giappone'),release_date=date(1983,1,1),release_precision='year',price=999,currency='JPY');c.releases.append(rel);db.commit();cid=c.id;mid=manual.id;rid=rel.id
        result=photos.apply(db,path);db.expire_all();c=db.get(Computer,cid)
        assert result['images_added']==result['incorrect_images_retired']==1
        assert db.get(ComputerImage,mid).caption=='Foto curata' and not db.get(ComputerImage,mid).is_primary
        assert (db.get(Release,rid).price,db.get(Release,rid).currency,db.get(Release,rid).release_date)==(999,'JPY',date(1983,1,1))
        assert next(i for i in c.images if i.is_primary).remote_url==row['photo']['image_url']


@pytest.mark.parametrize('field,value',[('caption','Scelta del curatore'),('author','Autore corretto'),('thumbnail_url','https://example.org/thumb.jpg'),('source_url','https://example.org/source'),('is_primary',False),('display_order',5)])
def test_edited_metadata_protect_manual_work(client,tmp_path,field,value):
    path,data=package(tmp_path,{'HC-6'})
    with SessionLocal() as db:
        c=card(db,data['records'][0],True);im=c.images[0];setattr(im,field,value);db.commit();iid=im.id
        result=photos.apply(db,path);db.expire_all()
        assert result['images_added']==result['incorrect_images_retired']==0 and getattr(db.get(ComputerImage,iid),field)==value
        assert count(db,Source)==count(db,ImportJob)==0


def test_local_upload_and_unrelated_legacy_cover_are_preserved(client,tmp_path):
    path,data=package(tmp_path,{'M290','VPC II'})
    with SessionLocal() as db:
        first=card(db,next(r for r in data['records'] if r['model_name']=='M290'));first.images.append(ComputerImage(local_filename='curated.png',caption='Caricamento manuale',is_primary=True))
        second=card(db,next(r for r in data['records'] if r['model_name']=='VPC II'));second.image_url='https://example.org/cover.jpg';db.commit()
        result=photos.apply(db,path);assert result['images_added']==0 and len(result['skipped'])==2 and count(db,ImportJob)==0
        assert first.images[0].local_filename=='curated.png' and second.image_url=='https://example.org/cover.jpg'


def test_exact_known_false_legacy_cover_is_repaired(client,tmp_path):
    path,data=package(tmp_path,{'HC-7'})
    with SessionLocal() as db:
        c=card(db,data['records'][0]);c.image_url=data['records'][0]['retire_images'][0]['expected']['remote_url'];db.commit();cid=c.id
        result=photos.apply(db,path);db.expire_all();c=db.get(Computer,cid)
        assert result['legacy_covers_retired']==1 and c.image_url is None and c.images[0].is_primary


def test_retire_only_cannot_substitute_another_model(client,tmp_path):
    path,data=package(tmp_path,{'Olivetti L1 M44'})
    with SessionLocal() as db:
        c=card(db,data['records'][0],True);db.commit();cid=c.id;result=photos.apply(db,path);db.expire_all();c=db.get(Computer,cid)
        assert result['incorrect_images_retired']==1 and result['images_added']==0
        assert not c.images and c.model_name=='Olivetti L1 M44' and c.description=='Testo curato'


@pytest.mark.parametrize('where',['source','refresh'])
def test_failures_restore_retired_images_and_all_writes(client,tmp_path,monkeypatch,where):
    path,data=package(tmp_path,{'HC-90'})
    def fail(*a,**k):raise RuntimeError('synthetic failure')
    if where=='source':monkeypatch.setattr(photos,'citation_source',fail)
    else:monkeypatch.setattr('app.catalog_store.refresh_pending',fail)
    with SessionLocal() as db:
        c=card(db,data['records'][0],True);db.commit();iid=c.images[0].id
        with pytest.raises(RuntimeError):photos.apply(db,path)
        assert count(db,ComputerImage)==1 and db.get(ComputerImage,iid)
        for cls in [Source,ImportJob,CatalogReconciliation]:assert count(db,cls)==0


def test_wrong_maker_is_rejected(client,tmp_path):
    path,data=package(tmp_path,{'HC-95'});data['records'][0]['manufacturer']='Victor do Brasil';path.write_text(json.dumps(data))
    with SessionLocal() as db:
        with pytest.raises(ValueError):photos.apply(db,path)
        assert count(db,Computer)==count(db,Source)==0
