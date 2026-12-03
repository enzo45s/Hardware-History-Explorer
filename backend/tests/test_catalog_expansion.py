"""Offline enrichment protects native identities, human work and date semantics."""
import importlib
import json
from datetime import date
import pytest
from sqlalchemy import select,func,update
from app.main import SessionLocal
from app.models import Computer,Manufacturer,Configuration,Specification,ComputerImage,Source,Release,Market,release_source
from app.import_models import ImportJob,ImportClaim,CatalogReconciliation
from app.importing import catalog_expansion as supplement, catalog_chronology as chronology
from app.description_attribution import attribution

@pytest.fixture(autouse=True)
def no_seed(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)


def count(db,cls):return db.scalar(select(func.count()).select_from(cls))


def card(db,name,maker='Olivetti',**kwargs):
    m=db.scalar(select(Manufacturer).where(Manufacturer.name==maker)) or Manufacturer(name=maker)
    c=Computer(manufacturer=m,model_name=name,configurations=[Configuration(variant_name='Scheda tecnica')],**kwargs)
    db.add(c);db.flush();return c


def small(tmp_path,*,models=(),dates=()):
    data,_=supplement.load()
    data['records']=[r for r in data['records'] if (r['manufacturer'],r['model_name']) in supplement.NEW|set(models)]
    keys={(r['manufacturer'],r['model_name']) for r in data['records']}
    data['photos']={k:v for k,v in data['photos'].items() if tuple(k.split('|',1)) in keys}
    data['corrections']=[r for r in data['corrections'] if (r['manufacturer'],r['model_name']) in keys]
    data['chronology']=[r for r in data['chronology'] if (r['manufacturer'],r['model_name']) in dates]
    data['research']={'scope_summary':{},'gaps':[],'limits':[]}
    path=tmp_path/'package.json';path.write_text(json.dumps(data));return path


def test_package_variant_ram_exact_photos_and_no_synthetic_dates():
    data,checksum=supplement.load();assert len(data['records'])==210 and len(checksum)==64
    records={(r['manufacturer'],r['model_name']):r for r in data['records']}
    def specs(m,n):return records[m,n]['configurations'][0]['specifications']
    def ram(m,n):return next(s['numeric_value'] for s in specs(m,n) if s['component_type']=='RAM' and s['property_name']=='Capacità')
    assert ram('Sony','HB-101')==16 and ram('Sony','HB-101P')==32
    assert ram('Sony','HB-10')==16 and ram('Sony','HB-10P')==64
    assert ram('Victor','HC-95A')==64
    assert records['Texas Instruments','TI-74 BASICALC']['releases'][0]['market']=='Mercato non documentato'
    assert all(r['date_kind']=='documented_production' for r in data['chronology'] if r['manufacturer']=='Olivetti' and r['model_name'] in ['M15 Plus','M28 SP'])
    assert ram('Rockwell','AIM 65')==1
    assert ram('Texas Instruments','TI-99/4A')==16
    assert not any(s['property_name']=='Memoria video' for s in specs('Texas Instruments','TI-99/4A'))
    assert not specs('Yamaha','CX5MIIB') and not specs('JVC','HC-7E / HC-7GB')
    assert len([r for r in data['records'] if r['manufacturer']=='National'])==13
    assert len([r for r in data['records'] if r['manufacturer']=='Victor'])==8
    assert len([r for r in data['records'] if r['manufacturer']=='Sony'])==33
    assert not any('MSX' in r.get('description','') for r in data['records'] if r['manufacturer'] in ['Texas Instruments','Rockwell'])
    assert all(r['model_name']!='HB-55D' for r in data['chronology'])
    for key in ['National|FS-4600F','National|FS-4700F','Hitachi|MB-H1']:
        assert not any(word in data['photos'][key][0]['image_url'].lower() for word in ['mainboard','monitor','pcb'])
    assert 'Talent|TPS-312' not in data['photos']
    assert all('path' not in r for r in data['research']['image_checks'])


def test_preview_creation_attribution_prices_and_idempotence(client,tmp_path,monkeypatch):
    monkeypatch.setattr('httpx.get',lambda *a,**k:pytest.fail('Unexpected network request'))
    path=small(tmp_path)
    with SessionLocal() as db:
        assert len(supplement.preview(db,path)['new_models'])==5
        assert count(db,Computer)==count(db,ImportJob)==0
        report=supplement.apply(db,path);db.expire_all()
        assert report['created']==5 and report['photographs_added']==5
        assert count(db,Computer)==5 and count(db,Manufacturer)==2
        for c in db.scalars(select(Computer)):
            assert c.description and c.images[0].is_primary and attribution(c)
            assert all(s.sources for s in c.configurations[0].specifications)
            assert c.releases[0].release_date and c.manufacturer.logo_url and c.manufacturer.sources
        ti=db.scalar(select(Computer).where(Computer.model_name=='TI-99/4A'));cid=ti.id
        assert ti.releases[0].price==525 and ti.releases[0].release_precision=='month'
        aim=db.scalar(select(Computer).where(Computer.model_name=='AIM 65'))
        assert 'marzo 1979' in aim.releases[0].catalog_details['commercialization_notes'][0]
        assert aim.releases[0].release_date.year==1978
        assert not db.scalar(select(ImportClaim.id).where(ImportClaim.status=='verified'))
        assert supplement.apply(db,path)['already_applied'] and count(db,ImportJob)==1
        db.delete(ti);db.commit()
        assert supplement.apply(db,path)['already_applied'] and count(db,Computer)==4
    assert client.get('/api/computers',params={'q':'AIM 65'}).json()['total']==1


def test_existing_company_alias_manual_profile_and_existing_computer_survive(client,tmp_path):
    path=small(tmp_path)
    with SessionLocal() as db:
        c=card(db,'TI-99/4A','Texas Instruments Incorporated',description='Testo curato')
        m=c.manufacturer;m.logo_url='https://example.org/curated-logo.svg';m.logo_author='Autore scelto';m.description='Storia curata';mid=m.id
        c.images.append(ComputerImage(remote_url='https://example.org/cover.jpg',is_primary=True))
        c.releases.append(Release(market=Market(name='Europa'),release_date=date(1982,1,1),release_precision='year',price=123,currency='GBP'))
        db.commit();cid=c.id;report=supplement.apply(db,path);db.expire_all();c=db.get(Computer,cid)
        assert report['created']==4 and count(db,Manufacturer)==2
        assert c.manufacturer_id==mid and c.description=='Testo curato'
        assert c.manufacturer.description=='Storia curata' and c.manufacturer.logo_author=='Autore scelto'
        assert c.manufacturer.logo_source_url is None
        assert c.releases[0].price==123 and c.releases[0].release_date.year==1982
        assert next(i.remote_url for i in c.images if i.is_primary)=='https://example.org/cover.jpg'


def test_msx_missing_cards_never_restored_and_variants_preserved(client,tmp_path):
    path=small(tmp_path,models={('Sony','HB-101'),('National','FS-4000')})
    with SessionLocal() as db:
        c=card(db,'FS-4000','National');c.configurations[0].variant_name='Dati generali del sistema'
        variant_cfg=Configuration(variant_name='Allestimento curato',specifications=[Specification(component_type='RAM',property_name='Capacità',numeric_value=128,unit='KB')])
        c.configurations.append(variant_cfg)
        c.configurations.append(Configuration(variant_name='Allestimento espanso',specifications=[Specification(component_type='RAM',property_name='Capacità',numeric_value=256,unit='KB')]))
        db.commit();cid=c.id;variant=variant_cfg.id
        report=supplement.apply(db,path);db.expire_all();c=db.get(Computer,cid)
        assert count(db,Computer)==6 and report['updated']==1
        assert any(r['model_name']=='HB-101' for r in report['skipped'])
        assert len(c.configurations)==3
        cfg=next(x for x in c.configurations if x.id==variant)
        ram=[s for s in cfg.specifications if s.component_type=='RAM' and s.property_name=='Capacità']
        assert len(ram)==1 and ram[0].numeric_value==128


def date_row(name='M24',year='1984',kind='documented_launch'):
    return {'manufacturer':'Olivetti','model_name':name,'release_date':year,'date_kind':kind,
            'source':{'title':'Fonte cronologica','url':'https://example.org/chronology'},'evidence':'Cronologia del modello documentata.'}


def test_legacy_year_is_replaced_without_losing_offer_identity_and_other_fields(client):
    row=date_row();row['announcement_date']='1984-03-29'
    with SessionLocal() as db:
        c=card(db,'M24');rel=Release(market=Market(name='Europa'),release_date=date(1983,1,1),release_precision='year',price=3000000,currency='ITL',catalog_details={'date_evidence':{'kind':'reference'},'reference_dates':['1983']});c.releases.append(rel)
        db.commit();rid=rel.id;cid=c.id;result=chronology.apply(db,[row],'synthetic');db.commit();db.expire_all();rel=db.get(Release,rid)
        assert result['dates_updated']==1 and not result['release_rows_created']
        assert (rel.price,rel.currency,rel.market.name)==(3000000,'ITL','Europa')
        assert rel.release_date.year==1984 and db.get(Computer,cid).announcement_date==date(1984,3,29)
        assert '1983' in rel.catalog_details['reference_dates'] and rel.catalog_details['date_sources']
        assert not chronology.preview(db,[row])['dates_to_update']


@pytest.mark.parametrize('protection',['documented','manual','verified','edited_reference','variant','verified_source'])
def test_chronology_does_not_replace_curated_conflicting_or_variant_dates(client,protection):
    with SessionLocal() as db:
        c=card(db,'M24');details={'date_evidence':{'kind':'reference'},'reference_dates':['1983']}
        if protection=='documented':details['date_evidence']['kind']='documented'
        if protection=='manual':details['date_manual']=True
        if protection=='edited_reference':details['reference_dates']=['1981']
        if protection=='variant':details['model_variant']='Allestimento specifico'
        rel=Release(market=Market(name='Europa'),release_date=date(1983,1,1),release_precision='year',catalog_details=details,sources=[Source(title='Fonte esistente')]);c.releases.append(rel);db.commit()
        if protection=='verified_source':db.execute(update(release_source).where(release_source.c.target_id==rel.id).values(verification_status='verified'));db.commit()
        if protection=='verified':
            job=ImportJob(provider='manual',filename='test.json',format='json',checksum='0'*64,raw_payload='[]');db.add(job);db.flush()
            from app.import_models import ImportRow
            ir=ImportRow(position=0,raw={},computer_id=c.id,status='updated',candidates=[c.id]);job.rows.append(ir);db.flush()
            ir.claims.append(ImportClaim(computer_id=c.id,source_id=rel.sources[0].id,entity='Release',target_id=rel.id,field='release_date',value={'value':'1983'},previous={},status='verified'));db.commit()
        result=chronology.apply(db,[date_row()],'synthetic');db.commit();db.expire_all()
        assert db.get(Release,rel.id).release_date.year==1983 and result['dates_updated']==0
        assert bool(result['conflicts'])==(protection=='documented')


def test_production_date_refines_yearless_price_with_independent_announcement_source(client):
    row=date_row('M15','1987-08','documented_production');row.update(announcement_date='1987',announcement_source={'title':'Presentazione','url':'https://example.org/announcement'},announcement_evidence='Presentato nel 1987.',note='Inizio produzione, prima vendita non accertata.')
    with SessionLocal() as db:
        c=card(db,'M15');rel=Release(market=Market(name='Europa'),price=100,currency='ITL',sources=[Source(title='Fonte del prezzo')]);c.releases.append(rel);db.commit();rid=rel.id
        chronology.apply(db,[row],'synthetic');db.commit();db.expire_all();rel=db.get(Release,rid)
        assert rel.release_date==date(1987,8,1) and rel.release_precision=='month' and rel.price==100
        assert rel.catalog_details['date_evidence']['kind']=='documented_production'
        claim=db.scalar(select(ImportClaim).where(ImportClaim.field=='announcement_date'))
        assert claim.source.url=='https://example.org/announcement'
        assert claim.evidence=='Presentato nel 1987.'


def test_marketing_year_stays_qualified_in_api_not_fabricated_launch(client,tmp_path):
    path=small(tmp_path,dates={('Olivetti','PCS 42')})
    with SessionLocal() as db:
        c=card(db,'PCS 42');db.commit();cid=c.id
        result=supplement.apply(db,path)
        assert result['supplement']['chronology']['dates_updated']==1
    data=client.get('/api/computers/'+str(cid)).json();release=data['display_releases'][0]
    assert release['release_date']=='1994' and release['date_evidence']['kind']=='documented_marketing'
    assert any('opuscolo' in n for n in release['commercialization_notes'])


@pytest.mark.parametrize('point',['chronology','refresh'])
def test_post_hook_failure_rolls_back_everything(client,tmp_path,monkeypatch,point):
    path=small(tmp_path)
    def fail(*a,**k):raise RuntimeError('synthetic failure')
    monkeypatch.setattr(chronology,'apply',fail) if point=='chronology' else monkeypatch.setattr('app.catalog_store.refresh_pending',fail)
    with SessionLocal() as db:
        with pytest.raises(RuntimeError):supplement.apply(db,path)
        for cls in [Computer,Manufacturer,Release,Specification,ComputerImage,Source,ImportJob,CatalogReconciliation]:assert count(db,cls)==0


def test_out_of_scope_creation_is_rejected(client,tmp_path):
    path=small(tmp_path);data=json.loads(path.read_text());data['new_models'].append('TI-99/8');path.write_text(json.dumps(data))
    with SessionLocal() as db:
        with pytest.raises(ValueError):supplement.apply(db,path)
        assert count(db,Computer)==count(db,Source)==0


@pytest.mark.parametrize('protection',['imported','manual','verified','missing_claim','changed_claim','extra_source'])
def test_mixed_ram_repair_requires_original_import_and_preserves_curators(client,protection):
    rule=next(r for r in supplement.load()[0]['corrections'] if r.get('imported_memory'))
    with SessionLocal() as db:
        c=card(db,rule['model_name'],rule['manufacturer']);memory=rule['imported_memory']
        sources=[Source(title='Fonte importata',url=u) for u in memory['source_urls']]
        spec=Specification(**rule['before'],sources=sources,catalog_details={'clean':True,'metric':'ram.capacity'})
        c.configurations[0].specifications.append(spec);db.commit()
        original=memory['original_claims'][0]
        if protection!='missing_claim':
            job=ImportJob(provider='manual',filename='original.json',format='json',checksum='1'*64,raw_payload='[]');db.add(job);db.flush()
            from app.import_models import ImportRow
            ir=ImportRow(position=0,raw={},computer_id=c.id,status='updated',candidates=[c.id]);job.rows.append(ir);db.flush()
            ir.claims.append(ImportClaim(computer_id=c.id,source_id=next(s.id for s in sources if s.url==original['source_url']),entity='Specification',target_id=spec.id,field='text_value',value={'value':original['value'] if protection!='changed_claim' else 'Contenuto cambiato'},previous={},status='pending'))
        if protection=='manual':spec.catalog_details={}
        if protection=='extra_source':spec.sources.append(Source(title='Fonte manuale',url='https://example.org/manual'))
        if protection=='verified':
            from app.models import spec_source
            db.execute(update(spec_source).where(spec_source.c.target_id==spec.id).values(verification_status='verified'))
        db.commit()
        assert supplement.correction_guard(db,spec,rule)==(protection=='imported')


def test_mixed_ram_applies_in_place_with_new_citation_and_retains_original_claim(client,tmp_path):
    data,_=supplement.load();rule=next(r for r in data['corrections'] if r.get('imported_memory'))
    path=small(tmp_path,models={(rule['manufacturer'],rule['model_name'])})
    with SessionLocal() as db:
        c=card(db,rule['model_name'],rule['manufacturer']);sources=[Source(title='Import precedente',url=u) for u in rule['imported_memory']['source_urls']]
        spec=Specification(**rule['before'],sources=sources,catalog_details={'clean':True,'metric':'ram.capacity'});c.configurations[0].specifications.append(spec);db.flush();sid=spec.id
        from app.import_models import ImportRow
        original=rule['imported_memory']['original_claims'][0]
        job=ImportJob(provider='manual',filename='original.json',format='json',checksum='2'*64,raw_payload='[]');db.add(job);db.flush()
        ir=ImportRow(position=0,raw={},computer_id=c.id,status='updated',candidates=[c.id]);job.rows.append(ir);db.flush()
        claim=ImportClaim(computer_id=c.id,source_id=next(s.id for s in sources if s.url==original['source_url']),entity='Specification',target_id=sid,field='text_value',value={'value':original['value']},previous={},status='pending');ir.claims.append(claim);db.commit();claim_id=claim.id
        result=supplement.apply(db,path);db.expire_all();spec=db.get(Specification,sid)
        assert result['specifications_corrected']==1 and spec.numeric_value==rule['after']['numeric_value']
        assert spec.text_value is None and spec.unit=='KB'
        assert spec.sources[0].url==rule['source']['url']
        assert db.get(ImportClaim,claim_id).status=='rejected' and db.get(ImportClaim,claim_id).value['value']==original['value']
        assert not db.scalar(select(ImportClaim.id).where(ImportClaim.status=='verified'))
