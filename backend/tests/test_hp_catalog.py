import importlib
import json
from datetime import date
import pytest
from sqlalchemy import select,func,update
from app.main import SessionLocal
from app.models import Computer,Manufacturer,Configuration,Specification,Source,ComputerImage,Release,Market,spec_source
from app.import_models import ImportClaim,ImportJob
from app.importing import hp_catalog as hp

@pytest.fixture(autouse=True)
def no_seed(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)


def package(tmp_path,*names):
    d,_=hp.load();d['records']=[r for r in d['records'] if r['model_name'] in names]
    for key in ('corrections','chronology','photo_corrections'):
        d[key]=[r for r in d[key] if r['model_name'] in names]
    d['photos']={k:v for k,v in d['photos'].items() if k.split('|',1)[1] in names}
    p=tmp_path/'hp.json';p.write_text(json.dumps(d));return p


def card(db,name,maker='HP',**kwargs):
    m=db.scalar(select(Manufacturer).where(Manufacturer.name==maker)) or Manufacturer(name=maker)
    c=Computer(manufacturer=m,model_name=name,configurations=[Configuration(variant_name='Scheda tecnica')],**kwargs)
    db.add(c);db.flush();return c


def test_scope_sources_and_historical_family_gaps():
    d,h=hp.load();assert len(h)==64 and len(d['records'])==33
    assert len(d['research']['reviewed_models'])==34 and not d['new_models'] and not d['renames']
    assert all(r['model_name']!='Integral Personal Computer 9808A' for r in d['records'])
    assert all(i['source'].get('url') and i['evidence'] for r in d['records'] for i in [r,*r['configurations'][0]['specifications'],*r['facts']])
    lookup={r['model_name']:r for r in d['records']}
    ram=next(s for s in lookup['HP 9816A']['configurations'][0]['specifications'] if s['component_type']=='RAM' and s['property_name']=='Capacità')
    assert ram['numeric_value']==128
    maximum=next(s for s in lookup['HP9000/382']['configurations'][0]['specifications'] if s['component_type']=='RAM')
    assert maximum['property_name']=='Opzioni di memoria' and '32 MB' in maximum['text_value']
    assert not any(s['component_type']=='ROM' for s in lookup['Jornada 720']['configurations'][0]['specifications'])
    assert not any(r['model_name']=='HP9000/332' for r in d['chronology'])
    assert {'HP 2116A','HP 1000 / 21MX','HP 3000 / Series II'} <= {r['model'] for r in d['research']['important_systems_checked'] if not r['present']}


def test_no_network_existing_only_aliases_curated_text_prices_and_replay(client,tmp_path,monkeypatch):
    monkeypatch.setattr('httpx.get',lambda *a,**kw:pytest.fail('Unexpected network request'))
    p=package(tmp_path,'HP9000/310','HP9000/382')
    with SessionLocal() as db:
        c=card(db,'HP9000/310','Hewlett-Packard',description='Testo curato dal proprietario')
        c.images.append(ComputerImage(remote_url='https://example.org/curated.jpg',is_primary=True))
        c.releases.append(Release(market=Market(name='Europa'),release_date=date(1985,1,1),release_precision='year',price=1234,currency='GBP'))
        db.commit();cid=c.id;rid=c.releases[0].id
        assert hp.preview(db,p)['existing_models']==1
        assert db.scalar(select(func.count()).select_from(ImportJob))==0
        result=hp.apply(db,p);db.expire_all();c=db.get(Computer,cid)
        assert result['created']==0 and result['updated']==1 and result['specifications_added']>=5
        assert c.description=='Testo curato dal proprietario' and len(c.images)==1
        assert c.releases[0].id==rid and c.releases[0].price==1234 and c.releases[0].currency=='GBP'
        assert not db.scalar(select(ImportClaim.id).where(ImportClaim.status=='verified'))
        n=db.scalar(select(func.count()).select_from(Specification));jobs=db.scalar(select(func.count()).select_from(ImportJob))
        assert hp.apply(db,p)['already_applied'];assert db.scalar(select(func.count()).select_from(Specification))==n
        assert db.scalar(select(func.count()).select_from(ImportJob))==jobs
        db.delete(c);db.commit();assert hp.apply(db,p)['already_applied'];assert db.scalar(select(func.count()).select_from(Computer))==0


@pytest.mark.parametrize('protected',[False,True])
def test_exact_legacy_ram_correction_respects_verified_values(client,tmp_path,protected):
    p=package(tmp_path,'HP 9816A');d,_=hp.load(p);rule=next(r for r in d['corrections'] if r['before']['component_type']=='RAM')
    with SessionLocal() as db:
        c=card(db,'HP 9816A');s=Specification(**rule['before'],sources=[Source(title='MAME original',url='https://github.com/mamedev/mame/blob/old/hp.cpp')]);c.configurations[0].specifications.append(s);db.commit();sid=s.id
        if protected:db.execute(update(spec_source).where(spec_source.c.target_id==sid).values(verification_status='verified'));db.commit()
        report=hp.apply(db,p);db.expire_all();s=db.get(Specification,sid)
        if protected:assert s.numeric_value==256 and report['protected']
        else:assert s.numeric_value==128 and s.unit=='KB' and s.sources[0].url==rule['source']['url']
        assert len([s for s in c.configurations[0].specifications if s.component_type=='RAM' and s.property_name=='Capacità'])==1


@pytest.mark.parametrize('changed',[False,True])
def test_wrong_itanium_photo_replaced_only_while_all_old_metadata_match(client,tmp_path,changed):
    p=package(tmp_path,'HP9000/320');d,_=hp.load(p);rule=d['photo_corrections'][0];photo=d['photos']['HP|HP9000/320'][0]
    with SessionLocal() as db:
        c=card(db,'HP9000/320');image=ComputerImage(**rule['expected']);c.images.append(image)
        if changed:image.caption='Annotazione fotografica del curatore'
        db.commit();old=image.id;cid=c.id
        r=hp.apply(db,p);db.expire_all();c=db.get(Computer,cid)
        if changed:assert any(i.id==old and i.is_primary for i in c.images);assert not r['supplement']['photo_corrections']
        else:
            assert all(i.id!=old for i in c.images)
            primary=next(i for i in c.images if i.is_primary);assert primary.source_url==photo['source_url'] and 'non fotografia del modello 320' in primary.caption
        assert all(i.author and i.license_name and i.source_url for i in c.images)


def test_reference_ram_with_documented_equal_quantity_is_promoted_without_human_verification(client,tmp_path):
    p=package(tmp_path,'HP9000/310')
    with SessionLocal() as db:
        c=card(db,'HP9000/310');s=Specification(component_type='RAM',property_name='Capacità',numeric_value=1,unit='MB',catalog_details={'clean':True,'metric':'ram.capacity','resolution_state':'reference','notes':['Valore di riferimento; dotazione di base non documentata.']},sources=[Source(title='MAME',url='https://github.com/mamedev/mame/blob/old/hp.cpp')]);c.configurations[0].specifications.append(s);db.commit();sid=s.id
        r=hp.apply(db,p);db.expire_all();assert r['supplement']['documented_reference_promotions']
        assert db.get(Specification,sid).catalog_details.get('resolution_state')!='reference'
        assert not db.scalar(select(ImportClaim.id).where(ImportClaim.status=='verified'))


def test_multiple_variant_ram_is_not_overwritten_and_transaction_rolls_back(client,tmp_path,monkeypatch):
    p=package(tmp_path,'HP 9816A')
    with SessionLocal() as db:
        c=card(db,'HP 9816A');c.configurations[0].variant_name='Configurazione curata';c.configurations[0].specifications=[Specification(component_type='RAM',property_name='Capacità',numeric_value=1,unit='MB')]
        c.configurations.append(Configuration(variant_name='Altra variante'));db.commit();cid=c.id
        def fail(*a,**kw):raise RuntimeError('interrupted')
        monkeypatch.setattr(hp.chronology,'apply',fail)
        with pytest.raises(RuntimeError,match='interrupted'):hp.apply(db,p)
        db.expire_all();c=db.get(Computer,cid)
        assert len(c.configurations)==2 and sum(len(cfg.specifications) for cfg in c.configurations)==1
        assert next(s for cfg in c.configurations for s in cfg.specifications).numeric_value==1
        assert db.scalar(select(func.count()).select_from(ImportJob))==0


def test_package_rejects_out_of_scope_unattributed_and_duplicate_assertions(tmp_path):
    p=package(tmp_path,'HP 9816A');original=json.loads(p.read_text())
    for mutate in [lambda d:d.update(new_models=['HP 3000']),lambda d:d['records'][0].update(manufacturer='IBM'),lambda d:d['records'][0]['configurations'][0]['specifications'][0].pop('source'),lambda d:d['records'][0]['configurations'][0]['specifications'].append(d['records'][0]['configurations'][0]['specifications'][0])]:
        d=json.loads(json.dumps(original));mutate(d);p.write_text(json.dumps(d))
        with pytest.raises((ValueError,KeyError)):hp.load(p)


def test_generic_descriptions_use_historical_hp_company_alias_without_replacing_prose():
    value='HP9000/310 è una workstation di Hewlett-Packard. MAME associa il modello all’anno 1985. Le configurazioni emulate documentano Motorola MC68010.'
    assert hp.replaceable_description('HP9000/310','HP',value)
    assert hp.replaceable_description('HP9000/310','Hewlett-Packard',value)
    assert not hp.replaceable_description('HP9000/310','HP',value+' Una nota scritta dal curatore.')
    assert not hp.replaceable_description('HP9000/310','HP','Il modello 310 aprì la serie 300 nel 1985.')
