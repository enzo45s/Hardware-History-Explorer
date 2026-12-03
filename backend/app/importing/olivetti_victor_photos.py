"""Reviewed photographs for existing Olivetti and Victor cards; preview first.

No network, creation of computers, or edits to historical/technical data.
Known false matches are removed only while their original metadata still agree.
"""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ..admin import catalog_lock
from ..import_models import CatalogReconciliation
from ..models import Computer, ComputerImage
from .catalog_aliases import alias_for
from .catalog_photos import citation_source
from .engine import stage
from .identity import computer_key
from .normalize import Citation

PACKAGE = Path(__file__).parent / 'data/olivetti-victor-photos-2026-12-v1.json'
ENTITY = 'olivetti_victor_ph'
MAKERS = {'Olivetti','Victor'}
IMAGE_FIELDS = ('remote_url','thumbnail_url','caption','author','license_name',
                'license_url','source_url','is_primary','display_order')


def canonical(url):
    p = urlsplit(url or '')
    # Commons adds analytics parameters to the same original. They identify
    # neither a different photo nor a curator's replacement image.
    if p.hostname == 'upload.wikimedia.org':
        return unquote(p.scheme+'://'+p.netloc+p.path)
    return unquote(url or '')


def load(path=PACKAGE):
    from ..main import ImageLinkInput
    raw = Path(path).read_bytes(); data = json.loads(raw); seen = set()
    if not 1 <= len(data['records']) <= 100: raise ValueError('Numero di schede fuori limite.')
    for row in data['records']:
        key = computer_key(row['manufacturer'],row['model_name'])
        if row['manufacturer'] not in MAKERS or key in seen: raise ValueError('Identità duplicata o fuori ambito.')
        seen.add(key)
        Citation.model_validate(row['source'])
        for citation in row.get('supporting_sources',[]): Citation.model_validate(citation)
        if not row['source'].get('url') or not row.get('evidence'): raise ValueError('Scheda priva di evidenza.')
        photo = row.get('photo')
        if photo:
            ImageLinkInput.model_validate(photo)
            if not all(photo.get(k) for k in ('author','license_name','source_url')) or not row.get('usage_basis'):
                raise ValueError('Foto senza attribuzione o condizioni.')
            if (row.get('image_kind') not in {'photograph','catalog_illustration'}
                    or row.get('match_kind') not in {'exact_model','documented_catalog','family_context'}):
                raise ValueError('Tipo di fotografia o abbinamento non supportato.')
            if row['match_kind']=='family_context' and not row.get('family_note'):
                raise ValueError('Immagine di famiglia non qualificata.')
        for rule in row.get('retire_images',[]):
            if set(rule['expected']) != set(IMAGE_FIELDS) or not rule.get('reason'):
                raise ValueError('Rettifica fotografica senza confronto completo.')
            if not rule['expected']['remote_url'] or rule['expected']['remote_url'].startswith('/uploads/'):
                raise ValueError('Una foto caricata a mano non è una rettifica automatica.')
        if not photo and not row.get('retire_images'): raise ValueError('Nessuna operazione fotografica.')
    return data,hashlib.sha256(raw).hexdigest()


def matches(image, rule):
    expected = rule['expected']
    return all((canonical(getattr(image,k)) == canonical(expected[k]) if k in ('remote_url','thumbnail_url')
                else getattr(image,k) == expected[k]) for k in IMAGE_FIELDS)


def plan(db,path=PACKAGE):
    data,checksum = load(path); index = {}
    for c in db.scalars(select(Computer).options(selectinload(Computer.manufacturer),selectinload(Computer.images))):
        index.setdefault(computer_key(c.manufacturer.name,c.model_name),[]).append(c)
    selected,skipped = [],[]
    for row in data['records']:
        key = computer_key(row['manufacturer'],row['model_name'])
        found = {c.id:c for c in index.get(key,[])}
        alias = alias_for(db,row['manufacturer'],row['model_name'])
        if alias: found[alias.computer_id] = db.get(Computer,alias.computer_id)
        reason = None
        if len(found)!=1: reason = 'Scheda assente o ambigua; nessuna creazione.'
        else:
            c = next(iter(found.values()))
            retired = [i for i in c.images if any(matches(i,r) for r in row.get('retire_images',[]))]
            # Never clear a legacy cover on a second URL guess: only these
            # specifically reviewed false matches are authorized.
            legacy = bool(c.image_url and any(canonical(c.image_url)==canonical(r['expected']['remote_url'])
                                              for r in row.get('retire_images',[])))
            empty = not (c.images or c.image_url)
            if retired or legacy or (empty and row.get('photo')):
                selected.append((row,c,retired,legacy)); continue
            reason = 'Foto già presente o metadati modificati: galleria e scelta del curatore conservate.'
        skipped.append({'manufacturer':row['manufacturer'],'model_name':row['model_name'],'reason':reason})
    return data,checksum,selected,skipped


def preview(db,path=PACKAGE):
    data,checksum,selected,skipped = plan(db,path)
    return {'version':data['version'],'checksum':checksum,'images_to_add':sum(bool(r.get('photo')) for r,c,old,legacy in selected),
        'incorrect_images_to_retire':sum(len(old) for r,c,old,legacy in selected),
        'models':[{'manufacturer':c.manufacturer.name,'model_name':c.model_name} for r,c,old,legacy in selected],
        'skipped':skipped,'research':data['research']}


def apply(db,path=PACKAGE):
    try: return _apply(db,path)
    except Exception:
        db.rollback(); raise


def _apply(db,path):
    catalog_lock(db)
    data,checksum,selected,skipped = plan(db,path)
    if any(v.get('checksum')==checksum for v in db.scalars(select(CatalogReconciliation.snapshot).where(CatalogReconciliation.entity==ENTITY))):
        db.rollback(); return {'version':data['version'],'already_applied':True,'images_added':0,'incorrect_images_retired':0}
    report = {'version':data['version'],'checksum':checksum,'images_added':0,'incorrect_images_retired':0,
              'legacy_covers_retired':0,'created_computers':0,'skipped':skipped,'changes':[]}
    if not selected:
        db.rollback(); return report
    records = [{'manufacturer':c.manufacturer.name,'model_name':c.model_name,'source':r['source'],'evidence':r['evidence']}
               for r,c,old,legacy in selected]
    job = stage(db,'manual',Path(path).name,'json',Path(path).read_bytes(),records=records,
                options={'upload':True,'existing_only':True,ENTITY:data['version']},commit=False)
    for imported,(row,c,old,legacy) in zip(job.rows,selected):
        if imported.status=='invalid': raise ValueError('Scheda non valida; operazione annullata.')
        imported.computer_id = c.id; imported.status = 'updated'; imported.error = None; imported.candidates = [c.id]
        before = {'image_url':c.image_url,'images':[{column.name:(getattr(i,column.name).isoformat() if hasattr(getattr(i,column.name),'isoformat') else getattr(i,column.name)) for column in ComputerImage.__table__.columns} for i in c.images]}
        for image in old:
            c.images.remove(image); report['incorrect_images_retired'] += 1
        if legacy:
            c.image_url = None; report['legacy_covers_retired'] += 1
        photo = row.get('photo'); image = None
        if photo and not any(canonical(i.remote_url)==canonical(photo['image_url']) for i in c.images) and canonical(c.image_url)!=canonical(photo['image_url']):
            image = ComputerImage(remote_url=photo['image_url'],**{k:v for k,v in photo.items() if k not in ('image_url','is_primary')},
                is_primary=not (c.image_url or any(i.is_primary for i in c.images)),
                display_order=max((i.display_order for i in c.images),default=-1)+1)
            c.images.append(image); db.flush(); report['images_added'] += 1
        citations = [row['source'],*row.get('supporting_sources',[])]
        if photo:
            citations.append({'title':'Fotografia documentata — '+row['model_name'],'url':photo['source_url'],
                'source_type':'image','author':photo['author'][:180],'license':photo['license_name']})
        for citation in citations:
            source = citation_source(db,citation)
            if source not in c.sources: c.sources.append(source)
        # Bad automatic-image citations are normally only image metadata. If
        # one is also in the bibliography, leave it for source review rather
        # than deleting a source that could support another assertion.
        report['changes'].append({'computer_id':c.id,'model_name':c.model_name,'manufacturer':c.manufacturer.name,
            'before':before,'retired_image_ids':[i.id for i in old],'added_image_id':image.id if image else None,
            'record':row})
    job.status = 'completed'; report['import_job_id'] = job.id
    db.add(CatalogReconciliation(entity=ENTITY,source_id=0,target_id=0,
        note='Sole fotografie: abbinamenti controllati e rettifiche esatte, dati e foto curate conservati.',snapshot=report))
    from ..catalog_store import refresh_pending
    db.flush(); refresh_pending(db,commit=False,locked=True); db.commit()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='Applica; senza opzione mostra solo l’anteprima.')
    args = parser.parse_args()
    from ..main import SessionLocal
    with SessionLocal() as db: result = apply(db) if args.apply else preview(db)
    print(json.dumps({k:v for k,v in result.items() if k != 'changes'},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
