"""A clean release starts from the owner's database, not bundled research."""
import importlib
import importlib.util
import pytest
from sqlalchemy import select, func
from app.main import SessionLocal
from app.models import Manufacturer, Computer, Source, Specification, Configuration, Base
from app.import_models import CatalogReconciliation
from app.cpu_normalization import apply as normalize_cpu
from app.clock_normalization import apply as normalize_clocks


@pytest.fixture(autouse=True)
def no_demo(monkeypatch):
    monkeypatch.setattr(importlib.import_module('app.main'),'seed',lambda db:None)


def test_fresh_release_does_not_inject_models_or_manufacturers(client):
    assert client.get('/api/computers').json()['total']==0
    assert client.get('/api/manufacturers').json()==[]
    assert client.get('/api/analytics').json()['total']==0
    for path in ['/api/admin/enrichment/preview','/api/admin/manufacturers/enrichment/report']:
        assert client.get(path).status_code==404
    assert client.post('/api/admin/manufacturers/enrichment/apply').status_code==404


def test_population_modules_are_absent_but_runtime_services_remain():
    for name in ['app.seed','app.manufacturer_enrichment','app.cpu_cleanup','app.clock_cleanup',
                 'app.importing.hp_catalog','app.importing.catalog_research',
                 'app.importing.mame','app.importing.enrichment','app.importing.__main__','app.manufacturer_reports']:
        assert importlib.util.find_spec(name) is None
    for name in ['app.cpu_normalization','app.clock_normalization','app.importing.engine',
                 'app.importing.bulk1000bit','app.archive']:
        assert importlib.util.find_spec(name) is not None


def test_retired_manufacturer_report_is_absent_and_manual_profiles_remain_editable(client):
    with SessionLocal() as db:
        maker=Manufacturer(name='Synthetic release company',country='Italia',
            sources=[Source(title='Synthetic company source',url='https://example.org/company')])
        db.add(maker);db.commit();mid=maker.id
    assert client.get('/api/admin/manufacturers/report').status_code==404
    response=client.put(f'/api/manufacturers/{mid}',json={'name':'Synthetic release company','description':'Testo curato'})
    assert response.status_code==200
    assert client.get(f'/api/manufacturers/{mid}/profile').json()['description']=='Testo curato'
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(CatalogReconciliation).where(
            CatalogReconciliation.entity=='manufacturer_profile'))==0


def test_runtime_keeps_cpu_and_clock_normalization_after_import(client):
    with SessionLocal() as db:
        c=Computer(manufacturer=Manufacturer(name='Synthetic'),model_name='Release fixture',
            configurations=[Configuration(variant_name='Base',specifications=[
                Specification(component_type='CPU',property_name='Modello',text_value='Intel 8088 / 8088 - 4.77 MHz')])])
        db.add(c);db.commit();cid=c.id
        normalize_cpu(db);normalize_clocks(db)
    record=client.get(f'/api/computers/{cid}').json()
    specs=record['configurations'][0]['specifications']
    assert next(s for s in specs if s['property_name']=='Modello')['text_value']=='Intel 8088'
    clock=next(s for s in specs if s['property_name']=='Frequenza')
    assert clock['numeric_value']==4.77 and clock['unit']=='MHz'


def test_finished_archive_restored_before_cli_corrections_is_upgraded_on_startup(client):
    from fastapi.testclient import TestClient
    from app.main import app
    with SessionLocal() as db:
        c=Computer(manufacturer=Manufacturer(name='Synthetic'),model_name='Restored archive',
            configurations=[Configuration(variant_name='Base',specifications=[
                Specification(component_type='CPU',property_name='Modello',text_value='Intel 8088 / 8088 - 4.77 MHz')])])
        db.add(c)
        db.add(CatalogReconciliation(entity='physical_cleanup',source_id=0,target_id=0,note='Restored finished archive',snapshot={}))
        db.commit();cid=c.id
    with TestClient(app) as restarted:
        specs=restarted.get(f'/api/computers/{cid}').json()['configurations'][0]['specifications']
        assert next(s for s in specs if s['property_name']=='Modello')['text_value']=='Intel 8088'
        assert next(s for s in specs if s['property_name']=='Frequenza')['numeric_value']==4.77
