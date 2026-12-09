"""Read-only publisher, run inside the API container by Export-HheCatalog.ps1.

Produces a candidate folder/ZIP outside Git. Never publishes or modifies a DB.
Only the explicit public catalog schema can leave the personal archive.
"""
import argparse
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import shutil
import tempfile
import zipfile
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app import models as m
from app.import_models import ImportClaim,CatalogReconciliation
from app.catalog_bundle import (FORMAT,ORDER,TABLES,LINKS,DETAILS,MAX_JSON,MAX_MEDIA,
    fields,serial,canonical,sha256,schema_hash,decode_rows,local_media,read_bundle,public_alias)
from app.catalog_cleanup import physical_mode
from app.cpu_normalization import enabled as cpu_enabled
from app.clock_normalization import enabled as clock_enabled
from app.description_attribution import attribution
from app.variant_context import family_attribution


def public_payload(db):
    tables={}
    for table in ORDER:
        rows=[]
        for raw in db.execute(select(table).order_by(*table.primary_key.columns)).mappings():
            row={name:serial(raw[name]) for name in fields(table)}
            if 'catalog_details' in row:
                row['catalog_details']={k:v for k,v in (row['catalog_details'] or {}).items() if k in DETAILS[table.name]}
            if table.name=='computer_aliases':row['original']=public_alias(row['original'] or {})
            if 'evidence' in row:row['evidence']=None
            rows.append(row)
        tables[table.name]=rows
    # Unused/import-only bibliography is not part of the public catalog.
    linked={r['source_id'] for t in LINKS if 'source_id' in t.c for r in tables[t.name]}
    tables['sources']=[r for r in tables['sources'] if r['id'] in linked]
    credits=[]
    for computer in db.scalars(select(m.Computer).order_by(m.Computer.id).options(selectinload(m.Computer.sources))):
        credit=attribution(computer) or family_attribution(computer)
        if credit:
            credits.append({'computer_id':computer.id,'description_sha256':sha256(computer.description.encode()),**credit})
    payload={'tables':tables,'description_attributions':credits,
        'policies':{'physical_catalog':physical_mode(db),'cpu':cpu_enabled(db),'clock':clock_enabled(db)}}
    decode_rows(payload)
    return payload


def source_licenses(db, ids):
    # Keep explicit license statements, not complete free-form import evidence.
    result=set()
    for source_id,evidence in db.execute(select(ImportClaim.source_id,ImportClaim.evidence).where(
        ImportClaim.source_id.in_(ids),ImportClaim.evidence.is_not(None))):
        for line in evidence.splitlines():
            if line.startswith('Licenza: '):result.add((source_id,line[len('Licenza: '):]))
    # A republished installation no longer has the owner's private import claims.
    for snapshot in db.scalars(select(CatalogReconciliation.snapshot).where(
        CatalogReconciliation.entity=='catalog_release')):
        for item in snapshot.get('source_licenses',[]):
            if item['source_id'] in ids:result.add((item['source_id'],item['statement']))
    return [{'source_id':source_id,'statement':statement} for source_id,statement in sorted(result)]


def export_catalog(db, uploads, destination, release):
    """Caller holds a consistent read transaction; destination must be new."""
    from PIL import Image
    destination=Path(destination)
    if destination.exists():raise ValueError('La cartella di destinazione esiste già.')
    archive=destination.with_suffix('.hhe-catalog.zip')
    if archive.exists():raise ValueError('Il pacchetto di destinazione esiste già.')
    destination.parent.mkdir(parents=True,exist_ok=True)
    work=Path(tempfile.mkdtemp(prefix='.catalog-',dir=destination.parent))
    try:
        payload=public_payload(db)
        if not payload['tables']['computers']:raise ValueError('Il catalogo locale è vuoto: nessun pacchetto da pubblicare.')
        raw=canonical(payload)
        if len(raw)>MAX_JSON:raise ValueError('Catalogo troppo grande per questo formato di distribuzione.')
        compressed=gzip.compress(raw,mtime=0)
        (work/'catalog.json.gz').write_bytes(compressed)
        files={'catalog.json.gz':{'size':len(compressed),'sha256':sha256(compressed)}}
        photos=local_media(payload)
        if photos:(work/'media').mkdir()
        for name in sorted(photos):
            source=Path(uploads)/name
            if source.is_symlink() or not source.is_file() or source.stat().st_size>MAX_MEDIA:
                raise ValueError('Fotografia locale mancante/non valida: '+name)
            with Image.open(source) as image:
                if image.width*image.height>20000000:raise ValueError('Fotografia locale troppo grande.')
                image.verify()
            target=work/'media'/name;shutil.copyfile(source,target)
            raw_photo=target.read_bytes()
            files['media/'+name]={'size':len(raw_photo),'sha256':sha256(raw_photo)}
        images=payload['tables']['computer_images']
        manifest={'format':FORMAT,'release':release,'created_at':datetime.now(timezone.utc).isoformat(),
            'schema_sha256':schema_hash(),'counts':{name:len(rows) for name,rows in payload['tables'].items()},
            'files':files,'local_media_files':len(photos),'external_images':sum(bool(i['remote_url']) for i in images),
            'image_credits_missing':[i['id'] for i in images if not i['author'] or not i['license_name']],
            'source_licenses':source_licenses(db,{s['id'] for s in payload['tables']['sources']}),
            'notice':'Testi, immagini e dati conservano attribuzioni e condizioni delle rispettive fonti. Nessuna licenza unica è attribuita ai materiali di terzi.',
            'excluded':'Importazioni originali, file Excel/HTML, code operative, errori, cronologie private, note delle associazioni, impostazioni e chiavi API.'}
        (work/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        read_bundle(work)
        for path in work.rglob('*'):path.chmod(0o755 if path.is_dir() else 0o644)
        work.chmod(0o755);work.rename(destination)
        archive_created=False
        try:
            with archive.open('xb') as zip_stream:
                archive_created=True
                with zipfile.ZipFile(zip_stream,'w',compression=zipfile.ZIP_DEFLATED) as out:
                    for path in sorted(destination.rglob('*')):
                        if path.is_file():out.write(path,'catalog/'+path.relative_to(destination).as_posix())
        except Exception:
            if archive_created:archive.unlink(missing_ok=True)
            raise
        return {'directory':str(destination),'archive':str(archive),'release':release,
            'systems':manifest['counts']['computers'],'manufacturers':manifest['counts']['manufacturers'],
            'local_media_files':len(photos),'external_images':manifest['external_images'],
            'images_with_incomplete_credits':len(manifest['image_credits_missing'])}
    finally:
        if work.exists():shutil.rmtree(work)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination',type=Path,required=True)
    parser.add_argument('--release',required=True)
    args=parser.parse_args()
    from app.main import engine,UPLOAD_DIR
    from app.admin import catalog_lock
    with Session(engine) as db:
        if engine.dialect.name=='postgresql':db.connection(execution_options={'isolation_level':'REPEATABLE READ'})
        catalog_lock(db)
        result=export_catalog(db,UPLOAD_DIR,args.destination,args.release)
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    main()
