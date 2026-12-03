from sqlalchemy import select, text
from app.main import engine, SessionLocal
from app.models import Manufacturer, Source, Computer
from app.catalog_revision import token, ensure_schema


def test_transactional_revision_covers_sql_associations_and_rollback(client):
    ensure_schema(engine)  # installation is repeatable
    first=client.get('/api/catalog/revision')
    assert first.headers['cache-control']=='no-store'
    initial=first.json()['revision']
    with SessionLocal() as db:
        maker=Manufacturer(name='Revision fixture'); db.add(maker); db.commit()
        maker_id=maker.id
    changed=client.get('/api/catalog/revision').json()['revision']
    assert changed!=initial
    with engine.begin() as conn:
        conn.execute(text('UPDATE manufacturers SET name=name WHERE id=:id'),{'id':maker_id})
    assert client.get('/api/catalog/revision').json()['revision']==changed
    with SessionLocal() as db:
        db.add(Source(title='Rolled back evidence',source_type='website')); db.flush(); db.rollback()
    assert client.get('/api/catalog/revision').json()['revision']==changed
    with SessionLocal() as db:
        maker=db.get(Manufacturer,maker_id)
        c=Computer(manufacturer=maker,model_name='Revision computer'); s=Source(title='Evidence',source_type='website')
        db.add_all([c,s]); db.commit(); cid,sid=c.id,s.id
    with engine.begin() as conn:
        conn.execute(text("UPDATE computers SET description='SQL edit' WHERE id=:c"),{'c':cid})
    before_link=client.get('/api/catalog/revision').json()['revision']
    with engine.begin() as conn:
        conn.execute(text('INSERT INTO computer_sources (target_id,source_id) VALUES (:c,:s)'),{'c':cid,'s':sid})
    assert client.get('/api/catalog/revision').json()['revision']!=before_link
    # Polling is a single lookup, with no incidental catalog writes.
    a=client.get('/api/catalog/revision').json()
    assert client.get('/api/catalog/revision').json()==a


def test_postgres_truncate_and_transactions(client):
    if engine.dialect.name!='postgresql':
        import pytest
        pytest.skip('PostgreSQL transactional/TRUNCATE triggers')
    before=client.get('/api/catalog/revision').json()['revision']
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO sources(title,source_type) VALUES ('One','website'),('Two','website')"))
    after=client.get('/api/catalog/revision').json()['revision']
    assert int(after.split(':')[-1])==int(before.split(':')[-1])+1
    with engine.begin() as conn:
        conn.execute(text('TRUNCATE sources CASCADE'))
    assert client.get('/api/catalog/revision').json()['revision']!=after


def test_concurrent_commits_are_not_lost(client):
    if engine.dialect.name!='postgresql':
        import pytest
        pytest.skip('PostgreSQL concurrent writers')
    from concurrent.futures import ThreadPoolExecutor
    initial=client.get('/api/catalog/revision').json()['revision']
    def write(index):
        with engine.begin() as conn:
            conn.execute(text("INSERT INTO sources(title,source_type) VALUES (:title,'website')"),{'title':f'Concurrent {index}'})
            # Both writes belong to one revision, even across different tables.
            conn.execute(text("INSERT INTO manufacturers(name) VALUES (:name)"),{'name':f'Concurrent maker {index}'})
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(write,range(8)))
    final=client.get('/api/catalog/revision').json()['revision']
    assert int(final.rsplit(':',1)[1])-int(initial.rsplit(':',1)[1])==8
