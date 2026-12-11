"""Portable public catalog: explicit data tables, integrity checks, fresh DB only.

This is the installation service, not a population/research CLI. The publisher
lives in tools and reads the owner's local database without changing it.
"""
from datetime import date, datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit, parse_qsl
from sqlalchemy import select, func, text, Date, DateTime, Float, Integer, Boolean, JSON
from . import models as m
from .import_models import ComputerAlias, CatalogReconciliation, ArchiveReset, ImportJob

FORMAT = 'hhe-public-catalog-v1'
DEFAULT_PATH = Path(__file__).resolve().parents[1] / 'catalog'
MAX_JSON = 64 * 1024 * 1024
MAX_MEDIA = 10 * 1024 * 1024
MAX_FILES = 20000
MAX_TOTAL = 512 * 1024 * 1024
ENTITIES = (m.Manufacturer,m.Category,m.Market,m.Source,m.Computer,m.Configuration,
    m.Specification,m.Release,m.Sale,m.Review,m.Fact,m.ComputerImage,ComputerAlias)
LINKS = (m.computer_category,m.manufacturer_source,m.computer_source,m.spec_source,
    m.release_source,m.sale_source,m.review_source,m.fact_source)
TABLES = {cls.__tablename__:cls.__table__ for cls in ENTITIES}
TABLES.update({t.name:t for t in LINKS})
ORDER = [t for t in m.Base.metadata.sorted_tables if t.name in TABLES]
DETAILS = {
    'configurations':{'catalog_clean','display_name','configuration_ids','model_variant','regional_variants'},
    'specifications':{'clean','metric','resolution_state','notes'},
    'releases':{'catalog_clean','model_variant','display_model_variant','date_scope','date_evidence',
        'date_sources','price_sources','reference_dates','reference_note','commercialization_notes','date_manual'},
}
URL_FIELDS = {'url','website','image_url','remote_url','thumbnail_url','source_url',
    'logo_url','logo_source_url','logo_license_url','description_source_url','description_license_url','license_url'}
SECRET_QUERY = {'token','api_key','apikey','access_token','password','authorization','signature',
    'x-amz-signature','x-amz-credential','session','sessionid'}


def public_alias(original, *, members=True):
    """Keep public variant labels/descriptions and IDs, not complete old snapshots."""
    result={}
    for key in ('configurations','releases','sales','reviews','facts'):
        if key in original:
            value=original[key]
            if not isinstance(value,list) or any(type(i) is not int or i<0 for i in value):
                raise ValueError('Ambito della variante non valido.')
            result[key]=value
    for key in ('model_name','manufacturer_name','description','announcement_date','announcement_precision'):
        if key in original:
            if original[key] is not None and not isinstance(original[key],str):raise ValueError('Testo della variante non valido.')
            result[key]=original[key]
    if 'configuration_names' in original:
        value=original['configuration_names']
        if not isinstance(value,dict) or any(not str(k).isdigit() or not isinstance(v,str) for k,v in value.items()):
            raise ValueError('Nomi delle configurazioni non validi.')
        result['configuration_names']=value
    if members and 'members' in original:
        if not isinstance(original['members'],list):raise ValueError('Varianti non valide.')
        result['members']=[public_alias(item,members=False) for item in original['members']]
    return result


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')


def fields(table):
    return [c.name for c in table.columns if not (table.name=='computer_images' and c.name=='created_at')]


def schema_hash():
    return sha256(canonical({name:[(c.name,str(c.type),c.nullable) for c in table.columns
        if c.name in fields(table)] for name,table in TABLES.items()}))


def serial(value):
    return value.isoformat() if isinstance(value,(date,datetime)) else value


def media_name(value):
    if not isinstance(value,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,119}',value) or '..' in value:
        raise ValueError('Nome di fotografia non valido nel catalogo pubblico.')
    if Path(value).suffix.lower() not in {'.webp','.png','.jpg','.jpeg','.gif'}:
        raise ValueError('Il catalogo pubblico può contenere soltanto fotografie raster.')
    return value


def validate_url(value):
    if not value:
        return
    if value.startswith('/media/'):
        media_name(value[len('/media/'):]);return
    url=urlsplit(value)
    if url.scheme not in ('http','https') or not url.netloc or url.username or url.password:
        raise ValueError('URL non pubblico o con credenziali: correggere il campo prima dell’esportazione.')
    if any(key.casefold() in SECRET_QUERY for key,_ in parse_qsl(url.query,keep_blank_values=True)):
        raise ValueError('URL con parametri riservati: correggere il campo prima dell’esportazione.')


def decode_rows(payload):
    if not isinstance(payload,dict) or set(payload)!={'tables','description_attributions','policies'}:
        raise ValueError('Contenuto del catalogo pubblico non valido.')
    if set(payload['tables'])!=set(TABLES):
        raise ValueError('Tabelle del catalogo pubblico non valide.')
    decoded={}
    for name,table in TABLES.items():
        rows=payload['tables'][name]
        if not isinstance(rows,list) or len(rows)>500000:
            raise ValueError('Numero di righe del catalogo non valido.')
        result=[];identities=set()
        for row in rows:
            if not isinstance(row,dict) or set(row)!=set(fields(table)):
                raise ValueError(f'Colonne non valide: {name}.')
            item={}
            for column in table.columns:
                if column.name not in row:continue
                value=row[column.name]
                if value is None:
                    if not column.nullable:raise ValueError(f'Valore obbligatorio mancante: {name}.{column.name}.')
                elif isinstance(column.type,Boolean):
                    if type(value) is not bool:raise ValueError('Booleano non valido.')
                elif isinstance(column.type,Integer):
                    if type(value) is not int or value<0:raise ValueError('Intero non valido.')
                elif isinstance(column.type,Float):
                    if type(value) not in (int,float) or not math.isfinite(value):raise ValueError('Numero non finito/non valido.')
                elif isinstance(column.type,DateTime):
                    value=datetime.fromisoformat(value)
                elif isinstance(column.type,Date):
                    value=date.fromisoformat(value)
                elif isinstance(column.type,JSON):
                    if not isinstance(value,dict):raise ValueError('Metadati non validi.')
                    if column.name=='catalog_details' and not set(value)<=DETAILS[name]:raise ValueError('Metadati operativi non ammessi.')
                    if name=='computer_aliases' and column.name=='original' and value!=public_alias(value):raise ValueError('Originali privati non ammessi.')
                else:
                    if not isinstance(value,str) or '\x00' in value or (column.type.length and len(value)>column.type.length):
                        raise ValueError(f'Testo non valido: {name}.{column.name}.')
                    if column.name in URL_FIELDS:validate_url(value)
                if column.name=='evidence' and value is not None:raise ValueError('Note operative non ammesse.')
                item[column.name]=value
            identity=tuple(item[c.name] for c in table.primary_key.columns)
            if identity in identities:raise ValueError('Identificativi duplicati nel catalogo.')
            identities.add(identity);result.append(item)
        decoded[name]=result
    policies=payload['policies']
    if not isinstance(policies,dict) or set(policies)!={'physical_catalog','cpu','clock'} or any(type(v) is not bool for v in policies.values()):
        raise ValueError('Politiche del catalogo non valide.')
    for credit in payload['description_attributions']:
        if not isinstance(credit,dict) or set(credit)!={'computer_id','description_sha256','title','url','license_url','method'}:
            raise ValueError('Attribuzione non valida.')
        if type(credit['computer_id']) is not int or not re.fullmatch('[a-f0-9]{64}',credit['description_sha256']):
            raise ValueError('Identità dell’attribuzione non valida.')
        validate_url(credit['url']);validate_url(credit['license_url'])
    return decoded


def local_media(payload):
    names=set()
    for table in payload['tables'].values():
        for row in table:
            if row.get('local_filename'):names.add(media_name(row['local_filename']))
            for key in URL_FIELDS:
                url=row.get(key)
                if isinstance(url,str) and url.startswith('/media/'):
                    names.add(media_name(url[len('/media/'):]))
    return names


def read_bundle(root):
    root=Path(root)
    if root.is_symlink() or (root/'media').is_symlink():raise ValueError('Collegamenti non ammessi nel pacchetto.')
    path=root/'manifest.json'
    if path.is_symlink() or path.stat().st_size>4*1024*1024:
        raise ValueError('Manifest del catalogo non valido.')
    manifest=json.loads(path.read_text(encoding='utf-8'))
    if manifest.get('format')!=FORMAT or manifest.get('schema_sha256')!=schema_hash():
        raise ValueError('Versione del catalogo non compatibile con questa applicazione.')
    files=manifest.get('files',{})
    if not isinstance(files,dict) or not files or len(files)>MAX_FILES or 'catalog.json.gz' not in files:
        raise ValueError('Elenco file del catalogo non valido.')
    if any(not isinstance(i,dict) or type(i.get('size')) is not int or i['size']<0 for i in files.values()):
        raise ValueError('Dimensioni dei file non valide.')
    if sum(i['size'] for i in files.values())>MAX_TOTAL:raise ValueError('Pacchetto troppo grande per la distribuzione incorporata.')
    for name,info in files.items():
        if name!='catalog.json.gz':
            if not name.startswith('media/'):raise ValueError('File non ammesso nel catalogo.')
            media_name(name[len('media/'):])
        file=root/name
        limit=MAX_JSON if name=='catalog.json.gz' else MAX_MEDIA
        if file.is_symlink() or not file.is_file() or file.resolve().parent!=(root if name=='catalog.json.gz' else root/'media').resolve():
            raise ValueError('File mancante o percorso non valido nel catalogo.')
        if file.stat().st_size>limit or file.stat().st_size!=info.get('size') or sha256(file.read_bytes())!=info.get('sha256'):
            raise ValueError('Integrità del catalogo non verificata.')
        if name.startswith('media/'):
            from PIL import Image
            with Image.open(file) as photo:
                if photo.width*photo.height>20000000:raise ValueError('Fotografia troppo grande.')
                photo.verify()
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if not actual<=set(files)|{'manifest.json','README.md'}:
        raise ValueError('Il pacchetto contiene file non dichiarati.')
    with gzip.open(root/'catalog.json.gz','rb') as stream:
        raw=stream.read(MAX_JSON+1)
    if len(raw)>MAX_JSON:raise ValueError('Catalogo decompresso troppo grande.')
    payload=json.loads(raw)
    decoded=decode_rows(payload)
    if manifest.get('counts')!={name:len(rows) for name,rows in decoded.items()}:
        raise ValueError('Conteggi del catalogo non corrispondenti.')
    if {name for name in files if name.startswith('media/')}!={'media/'+name for name in local_media(payload)}:
        raise ValueError('Fotografie del catalogo incomplete.')
    return manifest,payload,decoded


def occupied(db):
    if db.scalar(select(ArchiveReset.id).limit(1)) or db.scalar(select(ImportJob.id).limit(1)):
        return True
    if db.scalar(select(CatalogReconciliation.id).where(CatalogReconciliation.entity=='catalog_release').limit(1)):
        return True
    return any(db.execute(select(table).limit(1)).first() is not None for table in ORDER)


def install_if_empty(db, uploads, root=DEFAULT_PATH):
    """Never update/replace a user's archive, even for a newer bundled release."""
    from .admin import catalog_lock
    root=Path(root)
    if not (root/'manifest.json').exists():return {'status':'not_bundled'}
    created=[]
    try:
        catalog_lock(db)
        if occupied(db):
            db.rollback();return {'status':'existing_archive'}
        manifest,payload,decoded=read_bundle(root)
        uploads=Path(uploads);uploads.mkdir(parents=True,exist_ok=True)
        for name in sorted(local_media(payload)):
            source=root/'media'/name;target=uploads/name
            if target.is_symlink():raise ValueError('La fotografia di destinazione è un collegamento.')
            if target.exists():
                if sha256(target.read_bytes())!=manifest['files']['media/'+name]['sha256']:
                    raise ValueError('Fotografia locale già presente: installazione annullata senza sovrascriverla.')
            else:
                with target.open('xb') as out:
                    created.append(target)
                    with source.open('rb') as inp:shutil.copyfileobj(inp,out)
        for table in ORDER:
            if decoded[table.name]:db.execute(table.insert(),decoded[table.name])
        for flag,entity in [('physical_catalog','physical_cleanup'),('cpu','cpu_cleanup'),('clock','clock_cleanup')]:
            if payload['policies'][flag]:
                db.add(CatalogReconciliation(entity=entity,source_id=0,target_id=0,
                    note='Politica conservata dal catalogo pubblico.',snapshot={'version':FORMAT,'computers':[]}))
        if payload['policies']['physical_catalog']:
            from .catalog_schema import VERSION
            db.add(CatalogReconciliation(entity='catalog_rules',source_id=0,target_id=0,
                note='Regole correnti del catalogo distribuito.',snapshot={'version':VERSION}))
        db.add(CatalogReconciliation(entity='catalog_release',source_id=0,target_id=0,
            note='Prima installazione del catalogo pubblico.',snapshot={
                'format':FORMAT,'release':manifest['release'],'data_sha256':manifest['files']['catalog.json.gz']['sha256'],
                'counts':manifest['counts'],'description_attributions':payload['description_attributions'],
                'source_licenses':manifest.get('source_licenses',[])}))
        db.flush()
        if db.bind.dialect.name=='postgresql':
            for table in ORDER:
                if 'id' in table.c and table.c.id.primary_key:
                    maximum=db.scalar(select(func.max(table.c.id)))
                    if maximum is not None:
                        db.execute(text("SELECT setval(pg_get_serial_sequence(:table_name,'id'),:maximum,true)"),
                            {'table_name':table.name,'maximum':maximum})
        db.commit()
        return {'status':'installed','release':manifest['release'],'counts':manifest['counts']}
    except Exception:
        db.rollback()
        for file in created:file.unlink(missing_ok=True)
        raise
