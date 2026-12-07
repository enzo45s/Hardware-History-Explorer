"""Documented enrichment of existing HP cards. Offline; preview unless --apply."""
import argparse
import hashlib
import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ..models import Computer, Configuration
from ..source_policy import is_mame_source
from . import catalog_research as engine, catalog_chronology as chronology
from .catalog_aliases import alias_for
from .catalog_completion import general_configuration
from .catalog_photos import citation_source
from .dec_research import verified_spec
from .identity import computer_key, maker_key
from .normalize import Record, Spec, Citation
from .olivetti_victor_photos import IMAGE_FIELDS, matches
from .vocabulary import spec_values, quantity_equal

PACKAGE = Path(__file__).parent / 'data/hp-catalog-2026-12-v1.json'
ENTITY = 'hp_catalog'


def load(path=PACKAGE):
    from ..main import ImageLinkInput
    raw=Path(path).read_bytes(); data=json.loads(raw); keys=set()
    if data['new_models'] or data['renames']:
        raise ValueError('Il supplemento HP aggiorna solo le schede esistenti.')
    for r in data['records']:
        Record.model_validate(r); key=computer_key(r['manufacturer'],r['model_name'])
        if key[0]!='hp' or key in keys: raise ValueError('Identità HP duplicata o fuori ambito.')
        keys.add(key)
        if len(r['configurations'])!=1 or any(r.get(k) for k in ('sales','reviews','releases','categories')):
            raise ValueError('Configurazioni o eventi fuori ambito.')
        fields=set()
        for item in [r,*r.get('facts',[]),*r['configurations'][0]['specifications']]:
            Citation.model_validate(item['source'])
            if not item['source'].get('url') or not item.get('evidence'): raise ValueError('Dato senza fonte o evidenza.')
        for s in r['configurations'][0]['specifications']:
            field=tuple(s.get(k) for k in ('component_type','component_name','property_name'))
            if field in fields: raise ValueError('Specifica duplicata.')
            fields.add(field)
    for r in data['corrections']:
        if computer_key(r['manufacturer'],r['model_name']) not in keys: raise ValueError('Rettifica fuori ambito.')
        Spec.model_validate(r['before'])
        if r['after'] is not None: Spec.model_validate(r['after'])
        Citation.model_validate(r['source'])
        if not r['source'].get('url') or not r.get('evidence'): raise ValueError('Rettifica non documentata.')
    for key,photos in data['photos'].items():
        if computer_key(*key.split('|',1)) not in keys: raise ValueError('Fotografia fuori ambito.')
        for p in photos:
            ImageLinkInput.model_validate({k:v for k,v in p.items() if k!='permission_basis'})
            if not all(p.get(k) for k in ('permission_basis','author','license_name','source_url')):
                raise ValueError('Foto senza condizioni o attribuzione.')
    for r in data.get('photo_corrections',[]):
        if computer_key(r['manufacturer'],r['model_name']) not in keys or set(r['expected'])!=set(IMAGE_FIELDS):
            raise ValueError('Rettifica fotografica senza confronto completo.')
        if r['action'] not in ('retire','demote','caption') or not r.get('reason'):
            raise ValueError('Rettifica fotografica non documentata.')
        if not r['expected']['remote_url'] or r['expected']['remote_url'].startswith('/media/'):
            raise ValueError('Le fotografie locali non sono rettifiche automatiche.')
    chronology.validate(data['chronology'])
    if any(computer_key(r['manufacturer'],r['model_name']) not in keys for r in data['chronology']):
        raise ValueError('Cronologia fuori ambito.')
    return data,hashlib.sha256(raw).hexdigest()


def prepare(db,path=PACKAGE):
    data,checksum=load(path);index={}
    for c in db.scalars(select(Computer).options(selectinload(Computer.manufacturer),
            selectinload(Computer.configurations).selectinload(Configuration.specifications))):
        if maker_key(c.manufacturer.name)=='hp':index.setdefault(computer_key(c.manufacturer.name,c.model_name),[]).append(c)
    selected=[];skipped=[]
    for r in data['records']:
        key=computer_key(r['manufacturer'],r['model_name']);found={c.id:c for c in index.get(key,[])}
        alias=alias_for(db,r['manufacturer'],r['model_name'])
        aliased=db.get(Computer,alias.computer_id) if alias else None
        if aliased and maker_key(aliased.manufacturer.name)=='hp':found[aliased.id]=aliased
        if len(found)==1:selected.append((r,next(iter(found.values()))))
        else:skipped.append({'model_name':r['model_name'],'reason':'Scheda assente o ambigua; nessuna creazione.'})
    return data,checksum,selected,skipped


def preview(db,path=PACKAGE):
    data,checksum,selected,skipped=prepare(db,path)
    return {'version':data['version'],'checksum':checksum,'existing_models':len(selected),
        'documented_specifications':sum(len(r['configurations'][0]['specifications']) for r,c in selected),
        'selected_photographs':sum(len(data['photos'].get(r['manufacturer']+'|'+r['model_name'],[])) for r,c in selected),
        'chronology':chronology.preview(db,data['chronology']),'skipped':skipped,'research':data['research']}


def correction_guard(db,target,rule):
    if engine.legacy_spec(db,target):return True
    # Some prior imports combined one exact 1000bit assertion with a legacy one.
    # Only the reviewed source set AND exact before-value can authorize a fix.
    urls=rule.get('original_source_urls')
    return bool(urls and not verified_spec(db,target) and target.sources and all(s.url in urls for s in target.sources))


def finish(db,data,audit):
    corrections=[];promoted=[]
    rows={computer_key(r['manufacturer'],r['model_name']):r for r in data['records']}
    for change in audit:
        c=db.get(Computer,change['computer_id']);key=computer_key(c.manufacturer.name,c.model_name)
        for rule in data.get('photo_corrections',[]):
            if computer_key(rule['manufacturer'],rule['model_name'])!=key:continue
            original=next((i for i in c.images if matches(i,rule)),None)
            if original is None:continue
            before={k:getattr(original,k) for k in IMAGE_FIELDS}
            if rule['action']=='retire':c.images.remove(original)
            elif rule['action']=='demote':original.is_primary=False
            else:original.caption=rule['caption']
            corrections.append({'computer_id':c.id,'image_id':original.id,'action':rule['action'],'before':before,'reason':rule['reason']})
        # Prefer the newly added, reviewed overview after demoting an exact old
        # false match. A curator's changed primary image is never demoted.
        if not any(i.is_primary for i in c.images) and not c.image_url:
            new=next((i for i in c.images if i.id in change['image_ids']),None)
            if new:new.is_primary=True
        cfg=general_configuration(c)
        if cfg is None:continue
        record=rows.get(key)
        if record is None:
            record=next((r for r in data['records'] if alias_for(db,r['manufacturer'],r['model_name'],computer_id=c.id)),None)
        if record is None:continue
        incoming=record['configurations'][0]['specifications']
        for s in cfg.specifications:
            if (s.catalog_details or {}).get('resolution_state')!='reference' or verified_spec(db,s):continue
            evidence=[r for r in incoming if r['component_type']=='RAM' and r['property_name']=='Capacità'
                      and s.component_type=='RAM' and s.property_name=='Capacità'
                      and quantity_equal(s,{k:getattr(s,k) for k in ('numeric_value','text_value','unit')},
                                         {k:r.get(k) for k in ('numeric_value','text_value','unit')})]
            if len(evidence)!=1:continue
            url=evidence[0]['source']['url'];other=[src for src in s.sources if src.url!=url]
            if not all(is_mame_source(src) for src in other):continue
            before=s.catalog_details;s.catalog_details={};promoted.append({'specification_id':s.id,'before':before,'source':url})
    return {'chronology':chronology.apply(db,data['chronology'],data['version']),
            'photo_corrections':corrections,'documented_reference_promotions':promoted}


def apply(db,path=PACKAGE):
    return engine.apply(db,path,prepare_package=prepare,entity=ENTITY,source_factory=citation_source,
        identity_key=computer_key,correction_guard=correction_guard,post_apply=finish,configuration_picker=general_configuration,
        description_eligibility=replaceable_description)


def replaceable_description(model,maker,value):
    return maker_key(maker)=='hp' and any(engine.replaceable(model,alias,value)
        for alias in ('HP','Hewlett-Packard','Hewlett Packard','Hewlett-Packard Company'))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    from ..main import SessionLocal
    with SessionLocal() as db:result=apply(db) if args.apply else preview(db)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
