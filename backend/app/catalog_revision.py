"""Transactional catalog invalidation, including SQL/CLI writes outside the API."""
import uuid
from sqlalchemy import Table, Column, Integer, BigInteger, String, select
from .models import Base

state = Table('catalog_revision', Base.metadata,
    Column('id', Integer, primary_key=True), Column('epoch', String(36), nullable=False),
    Column('revision', BigInteger, nullable=False), Column('transaction_id', BigInteger))
TABLES = {'computers','manufacturers','categories','markets','configurations',
          'specifications','releases','sales','reviews','facts','sources','computer_images',
          'computer_category','computer_sources','manufacturer_sources','specification_sources',
          'release_sources','sale_sources','review_sources','fact_sources','computer_aliases','import_claims'}


def ensure_schema(engine):
    state.create(engine, checkfirst=True)
    with engine.begin() as conn:
        if engine.dialect.name == 'postgresql':
            conn.exec_driver_sql('SELECT pg_advisory_xact_lock(68484932)')
        if not conn.execute(select(state.c.id)).first():
            conn.execute(state.insert().values(id=1,epoch=str(uuid.uuid4()),revision=0))
        tables = [t for t in Base.metadata.sorted_tables if t.name in TABLES]
        if engine.dialect.name == 'postgresql':
            conn.exec_driver_sql('''CREATE OR REPLACE FUNCTION hhe_catalog_changed() RETURNS trigger AS $$
            BEGIN
              IF TG_OP = 'UPDATE' AND to_jsonb(NEW) IS NOT DISTINCT FROM to_jsonb(OLD) THEN RETURN NEW; END IF;
              UPDATE catalog_revision SET revision=revision+1, transaction_id=txid_current()
                WHERE id=1 AND transaction_id IS DISTINCT FROM txid_current();
              RETURN NULL;
            END; $$ LANGUAGE plpgsql''')
            for table in tables:
                name=table.name
                conn.exec_driver_sql(f'DROP TRIGGER IF EXISTS hhe_catalog_change ON "{name}"')
                conn.exec_driver_sql(f'CREATE TRIGGER hhe_catalog_change AFTER INSERT OR UPDATE OR DELETE ON "{name}" FOR EACH ROW EXECUTE FUNCTION hhe_catalog_changed()')
                conn.exec_driver_sql(f'DROP TRIGGER IF EXISTS hhe_catalog_truncate ON "{name}"')
                conn.exec_driver_sql(f'CREATE TRIGGER hhe_catalog_truncate AFTER TRUNCATE ON "{name}" FOR EACH STATEMENT EXECUTE FUNCTION hhe_catalog_changed()')
        elif engine.dialect.name == 'sqlite':
            for table in tables:
                changed=' OR '.join(f'NEW."{c.name}" IS NOT OLD."{c.name}"' for c in table.columns)
                for operation in ('INSERT','UPDATE','DELETE'):
                    guard=f' WHEN {changed}' if operation=='UPDATE' else ''
                    conn.exec_driver_sql(f'''CREATE TRIGGER IF NOT EXISTS hhe_revision_{table.name}_{operation.lower()}
                        AFTER {operation} ON "{table.name}"{guard}
                        BEGIN UPDATE catalog_revision SET revision=revision+1 WHERE id=1; END''')


def token(db):
    row=db.execute(select(state.c.epoch,state.c.revision).where(state.c.id==1)).one()
    return f'{row.epoch}:{row.revision}'
