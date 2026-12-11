"""Publication must preserve catalog/credits, omit private operations and never overwrite."""
import gzip
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
from datetime import date
import pytest
from PIL import Image
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from app.main import SessionLocal, engine, app
from app.models import (Base,Computer,Manufacturer,Configuration,Specification,Source,
    ComputerImage,Release,Market,Fact,spec_source)
from app.import_models import CatalogReconciliation,ImportJob,ImportRow,ImportClaim,ArchiveReset,ComputerAlias
from app.catalog_schema import ensure_schema
from app.catalog_bundle import install_if_empty,read_bundle,canonical,sha256,TABLES

_spec=importlib.util.spec_from_file_location('public_export',Path(__file__).resolve().parents[2]/'tools/export_catalog.py')
publisher=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(publisher)


def test_distributed_catalog_files_and_schema_are_valid():
    # CI runs with automatic loading disabled; still validate the real release
    # bytes so a corrupt gzip/photo or stale schema cannot ship unnoticed.
    from app.catalog_bundle import DEFAULT_PATH
    manifest,payload,rows=read_bundle(DEFAULT_PATH)
    assert rows['computers'] and rows['manufacturers'] and rows['sources']
    computer_ids={row['id'] for row in rows['computers']}
    assert all(row['computer_id'] in computer_ids for row in rows['computer_images'])
    assert all(credit['computer_id'] in computer_ids for credit in payload['description_attributions'])


@pytest.fixture(autouse=True)
def no_demo(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)


def hashes(db):
    return {t.name:sorted(repr(tuple(r)) for r in db.execute(select(t))) for t in Base.metadata.sorted_tables}


def package(tmp_path):
    uploads=tmp_path/'private-uploads';uploads.mkdir()
    for name in ['photo.webp','thumb.webp','unused.webp']:
        Image.new('RGB',(4,4),'green').save(uploads/name,'WEBP')
    (uploads/'private.txt').write_text('private owner document')
    with SessionLocal() as db:
        source=Source(id=91,title='Published manual',author='Original Author',url='https://example.org/manual')
        spec=Specification(id=1234,component_type='CPU',property_name='Modello',text_value='Zilog Z80',
            sources=[source],catalog_details={'clean':True,'private_note':'do-not-publish-this'})
        c=Computer(id=75,manufacturer=Manufacturer(id=50,name='Public Maker',country='Italia',logo_url='/media/thumb.webp'),
            model_name='Published computer',description='Testo con attribuzione.',sources=[source],
            configurations=[Configuration(variant_name='Scheda tecnica',specifications=[spec])],
            images=[ComputerImage(local_filename='photo.webp',thumbnail_url='/media/thumb.webp',author='Photo Author',license_name='CC BY 4.0',license_url='https://creativecommons.org/licenses/by/4.0/',source_url='https://example.org/photo',is_primary=True)],
            releases=[Release(market=Market(name='Europa'),release_date=date(1982,1,1),release_precision='year',price=399,currency='GBP',sources=[source],catalog_details={'price_sources':[91]})])
        db.add(c);db.flush()
        fact=Fact(computer_id=c.id,fact_type='Contesto',statement='Public historical context')
        db.add(fact);db.flush()
        db.add(ComputerAlias(manufacturer_key='public maker',model_key='published computer europe',
            original_name='Published computer (Europe)',computer_id=c.id,original={
                'configurations':[c.configurations[0].id],'facts':[fact.id],
                'description':'Public variant description','private_owner_note':'DO-NOT-PUBLISH-ALIAS'}))
        job=ImportJob(provider='manual',filename='private-owner.xlsx',format='json',checksum='a',raw_payload='OPENAI_API_KEY=sk-private-owner',request_options={'password':'private-password'})
        db.add(job);db.flush();row=ImportRow(job_id=job.id,position=0,raw={'private':'owner document'});db.add(row);db.flush()
        db.add(ImportClaim(row_id=row.id,computer_id=c.id,source_id=source.id,entity='Specification',target_id=spec.id,
            field='quantity',value={},previous={},status='verified',evidence='Private research notes\nLicenza: CC BY 4.0',review_note='PRIVATE REVIEW'))
        db.add(CatalogReconciliation(entity='admin_retirement',source_id=0,target_id=0,note='PRIVATE AUDIT',snapshot={
            'description_attributions':[{'computer_id':c.id,'description_sha256':sha256(c.description.encode()),
                'title':'Original article','url':source.url,'license_url':'https://creativecommons.org/licenses/by-sa/4.0/','method':'sintesi italiana'}]}))
        db.commit();before=hashes(db)
        result=publisher.export_catalog(db,uploads,tmp_path/'release','owner-test-v1')
        assert hashes(db)==before
    return tmp_path/'release',result


def empty_target():
    Base.metadata.drop_all(engine);Base.metadata.create_all(engine);ensure_schema(engine)


def rewrite(root,payload):
    compressed=gzip.compress(canonical(payload),mtime=0);(root/'catalog.json.gz').write_bytes(compressed)
    m=json.loads((root/'manifest.json').read_text());m['files']['catalog.json.gz']={'size':len(compressed),'sha256':sha256(compressed)}
    (root/'manifest.json').write_text(json.dumps(m))


def test_export_read_only_catalog_credits_no_jobs_originals_or_unused_files(tmp_path):
    root,result=package(tmp_path)
    manifest,payload,rows=read_bundle(root)
    text=canonical(payload).decode()
    assert not any(v in text for v in ['sk-private-owner','private-password','private-owner.xlsx','PRIVATE REVIEW','PRIVATE AUDIT','do-not-publish-this','DO-NOT-PUBLISH-ALIAS'])
    assert set(rows)==set(TABLES) and 'import_jobs' not in rows and 'catalog_reconciliations' not in rows
    assert payload['description_attributions'][0]['title']=='Original article'
    assert rows['sources'][0]['author']=='Original Author' and rows['computer_images'][0]['license_name']=='CC BY 4.0'
    assert rows['computer_aliases'][0]['original']['description']=='Public variant description'
    assert rows['computer_aliases'][0]['original']['facts']
    assert set(p.name for p in (root/'media').iterdir())=={'photo.webp','thumb.webp'}
    assert manifest['source_licenses']==[{'source_id':91,'statement':'CC BY 4.0'}]
    assert 'created_at' not in rows['computer_images'][0] and Path(result['archive']).is_file()


def test_first_install_roundtrip_sequences_idempotence_and_attribution(client,tmp_path):
    root,_=package(tmp_path);empty_target();photos=tmp_path/'published-photos'
    with SessionLocal() as db:
        assert install_if_empty(db,photos,root)['status']=='installed'
        c=db.get(Computer,75)
        assert c.manufacturer.name=='Public Maker' and c.releases[0].price==399
        assert c.manufacturer.logo_url=='/media/thumb.webp' and (photos/'thumb.webp').is_file()
        assert c.releases[0].catalog_details['price_sources']==[91]
        assert db.get(Specification,1234).text_value=='Zilog Z80'
        assert db.scalar(select(func.count()).select_from(ImportJob))==0
        before=hashes(db);db.rollback()
        assert install_if_empty(db,photos,root)['status']=='existing_archive' and hashes(db)==before
        db.add(Manufacturer(name='New local maker'));db.commit()
        assert db.scalar(select(Manufacturer.id).where(Manufacturer.name=='New local maker'))>50
        publisher.export_catalog(db,photos,tmp_path/'republished','republished-v1')
        manifest,_,_=read_bundle(tmp_path/'republished')
        assert manifest['source_licenses']==[{'source_id':91,'statement':'CC BY 4.0'}]
    assert (photos/'photo.webp').read_bytes()==(root/'media/photo.webp').read_bytes()
    record=client.get('/api/computers/75').json()
    assert record['description_attribution']['license_url']=='https://creativecommons.org/licenses/by-sa/4.0/'


def test_existing_archive_is_not_parsed_or_replaced_even_with_bad_bundle(tmp_path):
    root,_=package(tmp_path);(root/'manifest.json').write_text('{invalid')
    with SessionLocal() as db:
        before=hashes(db);db.rollback()
        assert install_if_empty(db,tmp_path/'photos',root)['status']=='existing_archive'
        assert hashes(db)==before


def test_explicit_reset_never_repopulates(tmp_path):
    root,_=package(tmp_path);empty_target()
    with SessionLocal() as db:
        db.add(ArchiveReset(note='User intentionally emptied archive',counts={},snapshot={},reconciliation_cutoff=0));db.commit()
        assert install_if_empty(db,tmp_path/'photos',root)['status']=='existing_archive'
        assert not db.scalar(select(Computer.id))


@pytest.mark.parametrize('bad',['digest','traversal','url_credentials','foreign_key'])
def test_corrupt_packages_fail_atomically_without_photos_or_partial_rows(tmp_path,bad):
    root,_=package(tmp_path);_,payload,_=read_bundle(root);empty_target();photos=tmp_path/'photos'
    if bad=='digest':(root/'catalog.json.gz').write_bytes(b'broken')
    elif bad=='traversal':
        manifest=json.loads((root/'manifest.json').read_text());manifest['files']['../private.txt']={'size':0,'sha256':'0'*64};(root/'manifest.json').write_text(json.dumps(manifest))
    elif bad=='url_credentials':
        payload['tables']['sources'][0]['url']='https://user:secret@example.org/x';rewrite(root,payload)
    else:
        payload['tables']['computers'][0]['manufacturer_id']=9999;rewrite(root,payload)
    with SessionLocal() as db:
        with pytest.raises((ValueError,IntegrityError)):
            install_if_empty(db,photos,root)
        assert not db.scalar(select(Computer.id)) and not db.scalar(select(Manufacturer.id))
    assert not photos.exists() or not list(photos.iterdir())


def test_export_rejects_tokenized_urls_without_modifying_owner_db(tmp_path):
    root,_=package(tmp_path)
    with SessionLocal() as db:
        db.get(Source,91).url='https://example.org/?api_key=SECRET';db.commit();before=hashes(db)
        with pytest.raises(ValueError,match='riservati'):
            publisher.export_catalog(db,tmp_path/'private-uploads',tmp_path/'blocked','bad-url')
        assert hashes(db)==before and not (tmp_path/'blocked').exists()


def test_existing_candidate_zip_is_never_deleted(tmp_path):
    package(tmp_path);existing=tmp_path/'candidate.hhe-catalog.zip';existing.write_bytes(b'prior candidate')
    with SessionLocal() as db:
        with pytest.raises(ValueError,match='esiste'):
            publisher.export_catalog(db,tmp_path/'private-uploads',tmp_path/'candidate','new')
    assert existing.read_bytes()==b'prior candidate'


def test_startup_bundle_install_is_first_boot_only(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    root,_=package(tmp_path);empty_target()
    monkeypatch.setenv('HHE_CATALOG_AUTOLOAD','1');monkeypatch.setenv('HHE_CATALOG_PATH',str(root))
    with TestClient(app) as c:assert c.get('/api/computers').json()['total']==1
    with SessionLocal() as db:before=hashes(db)
    with TestClient(app) as c:assert c.get('/api/computers').json()['total']==1
    with SessionLocal() as db:assert hashes(db)==before
