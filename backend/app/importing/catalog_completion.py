"""Sourced Olivetti/Osborne/Altair supplement. Preview unless --apply; existing cards only."""
import argparse
import hashlib
import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ..models import Computer, Configuration
from ..import_models import ImportClaim
from . import catalog_research as engine, catalog_chronology as chronology
from .catalog_aliases import alias_for
from .catalog_photos import citation_source
from .identity import computer_key
from .normalize import Record, Spec, Citation
from .dec_research import verified_spec

PACKAGE=Path(__file__).parent/'data/catalog-completion-2026-12-v1.json'
ENTITY='catalog_completion'
MAKERS={'Olivetti','Osborne','Osborne/Nuevo','MITS'}


def load(path=PACKAGE):
    raw=Path(path).read_bytes(); data=json.loads(raw); keys=set()
    if data['new_models'] or data['renames'] or data['photos']:
        raise ValueError('Il supplemento non crea, rinomina o fotografa sistemi.')
    for row in data['records']:
        Record.model_validate(row); key=(row['manufacturer'],row['model_name'])
        if key in keys or key[0] not in MAKERS: raise ValueError('Identità duplicata o fuori ambito.')
        if key[0]=='MITS' and not key[1].startswith('Altair '): raise ValueError('Modello MITS fuori ambito.')
        keys.add(key)
        if len(row['configurations'])!=1 or any(row.get(k) for k in ('sales','reviews','releases','categories')):
            raise ValueError('Dati fuori ambito.')
        fields=set()
        for item in [row,*row.get('facts',[]),*row['configurations'][0]['specifications']]:
            Citation.model_validate(item['source'])
            if not item['source'].get('url') or not item.get('evidence'): raise ValueError('Dato privo di fonte o evidenza.')
        for spec in row['configurations'][0]['specifications']:
            field=tuple(spec.get(k) for k in ('component_type','component_name','property_name'))
            if field in fields: raise ValueError('Specifica duplicata.')
            fields.add(field)
    for rule in data['corrections']:
        if (rule['manufacturer'],rule['model_name']) not in keys: raise ValueError('Rettifica fuori ambito.')
        Spec.model_validate(rule['before'])
        if rule['after'] is not None: Spec.model_validate(rule['after'])
        Citation.model_validate(rule['source'])
        if not rule.get('evidence') or not rule['source'].get('url'): raise ValueError('Rettifica senza evidenza.')
    chronology.validate(data['chronology'])
    if any((r['manufacturer'],r['model_name']) not in keys for r in data['chronology']):
        raise ValueError('Cronologia fuori ambito.')
    return data,hashlib.sha256(raw).hexdigest()


def prepare(db,path=PACKAGE):
    data,checksum=load(path);index={}
    for c in db.scalars(select(Computer).options(selectinload(Computer.manufacturer),
            selectinload(Computer.configurations).selectinload(Configuration.specifications))):
        index.setdefault(computer_key(c.manufacturer.name,c.model_name),[]).append(c)
    selected=[];skipped=[]
    for row in data['records']:
        key=(row['manufacturer'],row['model_name'])
        matches={c.id:c for c in index.get(computer_key(*key),[])}
        alias=alias_for(db,*key)
        if alias: matches[alias.computer_id]=db.get(Computer,alias.computer_id)
        if len(matches)==1:selected.append((row,next(iter(matches.values()))))
        else:skipped.append({'manufacturer':key[0],'model_name':key[1],'reason':'Scheda assente o ambigua; nessuna creazione.'})
    return data,checksum,selected,skipped


def correction_guard(db,target,rule):
    if engine.legacy_spec(db,target): return True
    # One former "words, width unknown" assertion is resolved by actual board
    # documentation. Exact before value + original source allowlist + no human
    # verification are required; other third-party/manual assertions survive.
    return (rule.get('original_source_urls') and not verified_spec(db,target)
            and target.sources and all(s.url in rule['original_source_urls'] for s in target.sources)
            and rule['manufacturer']=='MITS' and rule['model_name']=='Altair 680b'
            and rule['before']['component_type']=='RAM')


def preview(db,path=PACKAGE):
    data,checksum,selected,skipped=prepare(db,path)
    return {'version':data['version'],'checksum':checksum,'existing_models':len(selected),
        'documented_specifications':sum(len(r['configurations'][0]['specifications']) for r,c in selected),
        'skipped':skipped,'chronology':chronology.preview(db,data['chronology']),'research':data['research']}


def finish(db,data,audit):
    superseded=[]
    for change in audit:
        for entry in change['specifications']:
            if 'before' not in entry: continue
            before=entry['before']
            rule=next((r for r in data['corrections'] if r.get('original_source_urls')
                       and all(before.get(k)==v for k,v in r['before'].items())),None)
            if rule is None: continue
            for claim in db.scalars(select(ImportClaim).where(ImportClaim.entity=='Specification',
                    ImportClaim.target_id==before['id'],ImportClaim.status=='pending')):
                if (claim.field=='text_value' and claim.value=={'value':before['text_value']}
                        and claim.source.url in rule['original_source_urls']):
                    claim.status='rejected';claim.review_note='Rettifica documentata esplicita: '+data['version']+'; originale conservato nell’audit.'
                    superseded.append(claim.id)
    return {'chronology':chronology.apply(db,data['chronology'],data['version']),
            'superseded_claims':superseded}


def general_configuration(computer):
    cfg=engine.configuration(computer)
    if cfg is not None: return cfg
    # The physical catalog can rename the shared sheet to this canonical name.
    # This supplement supports multiple variants with conflict checks; older
    # importers keep their stricter single-configuration eligibility rules.
    canonical=[cfg for cfg in computer.configurations if cfg.variant_name=='Scheda tecnica']
    return canonical[0] if len(canonical)==1 else None


def apply(db,path=PACKAGE):
    return engine.apply(db,path,prepare_package=prepare,entity=ENTITY,source_factory=citation_source,
        identity_key=computer_key,correction_guard=correction_guard,
        post_apply=finish,configuration_picker=general_configuration)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    from ..main import SessionLocal
    with SessionLocal() as db: report=apply(db) if args.apply else preview(db)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
