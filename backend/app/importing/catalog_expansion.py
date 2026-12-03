"""Offline MSX, Olivetti chronology, Texas Instruments and Rockwell supplement.

Read-only preview by default. Only the five explicitly requested additions may
be created; absent existing cards are never restored. No network calls.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ..admin import historical_date
from ..models import Computer, Configuration, Manufacturer
from ..import_models import ImportClaim
from .dec_research import verified_spec
from . import catalog_research as engine, catalog_chronology as chronology
from .catalog_aliases import alias_for
from .catalog_photos import citation_source
from .identity import computer_key, maker_key
from .normalize import Record, Spec, Citation

PACKAGE = Path(__file__).parent / 'data/catalog-expansion-2026-12-v1.json'
ENTITY = 'catalog_expansion'
NEW = {('Texas Instruments', 'TI-99/4'), ('Texas Instruments', 'TI-99/4A'),
       ('Texas Instruments', 'Compact Computer 40 (CC-40)'),
       ('Texas Instruments', 'TI-74 BASICALC'), ('Rockwell', 'AIM 65')}
MAKERS = {'Sony','National','Victor','Canon','Casio','Ciel','Eurohard','Frael','Fujitsu',
          'Goldstar','Gradiente','Hitachi','JVC','Kawai','Mitsubishi','Olympia','Panasonic',
          'Philips','Pioneer','Samsung','Sanyo','Sharp / Epcom','Spectravideo','Talent',
          'Toshiba','Yamaha','Yashica','Yeno','Bawareth','Texas Instruments','Rockwell'}


def scoped_key(maker, model):
    key = computer_key(maker, model)
    if maker_key(maker) in {'texas instruments','texas instruments inc','texas instruments inc.',
                            'texas instruments incorporated','ti'}:
        return ('texas instruments', key[1])
    if maker_key(maker) in {'rockwell','rockwell international','rockwell international corporation'}:
        return ('rockwell', key[1])
    return key


def load(path=PACKAGE):
    from ..main import ImageLinkInput
    raw = Path(path).read_bytes(); data = json.loads(raw)
    if set(data['new_models']) != {name for _,name in NEW} or data['renames']:
        raise ValueError('Creazioni o rinomine fuori ambito.')
    keys = set()
    for row in data['records']:
        Record.model_validate(row); key = (row['manufacturer'],row['model_name'])
        if row['manufacturer'] not in MAKERS or key in keys:
            raise ValueError('Modello duplicato o produttore fuori ambito.')
        keys.add(key)
        if len(row['configurations']) != 1 or row.get('sales') or row.get('reviews'):
            raise ValueError('Configurazioni o eventi fuori ambito.')
        if row.get('releases') and key not in NEW:
            raise ValueError('Le date esistenti richiedono il percorso cronologico conservativo.')
        fields = set()
        for spec in row['configurations'][0]['specifications']:
            field = tuple(spec.get(k) for k in ('component_type','component_name','property_name'))
            if field in fields: raise ValueError('Specifica duplicata.')
            fields.add(field)
        for item in [row,*row.get('facts',[]),*row.get('releases',[]),*row['configurations'][0]['specifications']]:
            Citation.model_validate(item['source'])
            if not item.get('evidence') or not item['source'].get('url'):
                raise ValueError('Dato privo di fonte o evidenza.')
    if not NEW <= keys: raise ValueError('Nuovi modelli mancanti.')
    for rule in data['corrections']:
        if (rule['manufacturer'],rule['model_name']) not in keys: raise ValueError('Rettifica fuori ambito.')
        Spec.model_validate(rule['before'])
        if rule['after'] is not None: Spec.model_validate(rule['after'])
        Citation.model_validate(rule['source'])
        if not rule.get('evidence'): raise ValueError('Rettifica senza evidenza.')
        if 'imported_memory' in rule:
            memory = rule['imported_memory']
            match = re.match(r'^(\d+(?:\.\d+)?)\s+(?:KiB|KB)\s*\+', rule['before'].get('text_value') or '')
            if (rule['before']['component_type'] != 'RAM' or not rule['after']
                    or not match or float(match[1]) != rule['after'].get('numeric_value')
                    or not memory.get('source_urls') or not memory.get('original_claims')):
                raise ValueError('Rettifica del campo misto non supportata.')
    for key,photos in data['photos'].items():
        if tuple(key.split('|',1)) not in keys: raise ValueError('Foto fuori ambito.')
        for photo in photos:
            ImageLinkInput.model_validate({k:v for k,v in photo.items() if k != 'permission_basis'})
            if not all(photo.get(k) for k in ('permission_basis','author','license_name','source_url')):
                raise ValueError('Immagine senza attribuzione o condizioni.')
    for profile in data['manufacturer_profiles']:
        if profile['name'] not in {m for m,n in NEW}: raise ValueError('Profilo fuori ambito.')
        Citation.model_validate(profile['source'])
        for field in ('founded','ceased'):
            if profile.get(field): historical_date(profile[field])
        for field in ('logo_url','logo_source_url','logo_license_url','description_source_url','description_license_url','website'):
            if profile.get(field): Citation.model_validate({'title':field,'url':profile[field]})
    chronology.validate(data['chronology'])
    if any(r['manufacturer'] not in MAKERS|{'Olivetti'} for r in data['chronology']):
        raise ValueError('Cronologia fuori ambito.')
    return data,hashlib.sha256(raw).hexdigest()


def prepare(db,path=PACKAGE):
    data,checksum = load(path); index = {}
    for c in db.scalars(select(Computer).options(selectinload(Computer.manufacturer),
            selectinload(Computer.configurations).selectinload(Configuration.specifications))):
        index.setdefault(scoped_key(c.manufacturer.name,c.model_name),[]).append(c)
    selected,skipped = [],[]
    for row in data['records']:
        key = (row['manufacturer'],row['model_name'])
        matches = {c.id:c for c in index.get(scoped_key(*key),[])}
        alias = alias_for(db,*key)
        if alias: matches[alias.computer_id] = db.get(Computer,alias.computer_id)
        if len(matches)>1:
            skipped.append({'manufacturer':key[0],'model_name':key[1],'reason':'Identità ambigua; nessuna fusione.'}); continue
        c = next(iter(matches.values()),None)
        if c is None and key not in NEW:
            skipped.append({'manufacturer':key[0],'model_name':key[1],'reason':'Scheda assente: non viene ricreata.'}); continue
        if c and c.configurations and engine.configuration(c) is None:
            skipped.append({'manufacturer':key[0],'model_name':key[1],'reason':'Configurazioni sostanziali senza scheda generale univoca.'}); continue
        selected.append((row,c))
    return data,checksum,selected,skipped


def preview(db,path=PACKAGE):
    data,checksum,selected,skipped = prepare(db,path)
    return {'version':data['version'],'checksum':checksum,
        'existing_models':sum(c is not None for r,c in selected),
        'new_models':[r['model_name'] for r,c in selected if c is None],
        'documented_specifications':sum(len(r['configurations'][0]['specifications']) for r,c in selected),
        'selected_photographs':sum(len(data['photos'].get(r['manufacturer']+'|'+r['model_name'],[])) for r,c in selected),
        'chronology':chronology.preview(db,data['chronology']),'skipped':skipped,
        'research':{'scope':data['research']['scope_summary'],'gaps':data['research']['gaps'],'limits':data['research']['limits']}}


def finish(db,data,audit):
    report = {'chronology':chronology.apply(db,data['chronology'],data['version']), 'manufacturer_fields':[]}
    for profile in data['manufacturer_profiles']:
        makers = [m for m in db.scalars(select(Manufacturer)) if scoped_key(m.name,'')[0]==scoped_key(profile['name'],'')[0]]
        if len(makers)!=1: continue
        maker = makers[0]; changes = {}
        # Fill empty fields only. An existing logo is one attribution unit; never
        # attach new credits or a new license to a curator's old picture.
        fields = ['country','legal_name','headquarters','founders','website','description']
        if not maker.logo_url: fields += ['logo_url','logo_author','logo_license','logo_license_url','logo_source_url']
        for field in fields:
            if not getattr(maker,field) and profile.get(field):
                changes[field] = {'before':getattr(maker,field),'after':profile[field]}; setattr(maker,field,profile[field])
        if maker.description == profile['description']:
            for field in ['description_author','description_source_url','description_license_url']:
                if not getattr(maker,field):setattr(maker,field,profile[field]); changes[field]={'before':None,'after':profile[field]}
        for field in ('founded','ceased'):
            if getattr(maker,field) is None and profile.get(field):
                value,precision = historical_date(profile[field]); setattr(maker,field,value);setattr(maker,field+'_precision',precision)
                changes[field]={'before':None,'after':profile[field]}
        s = citation_source(db,profile['source'])
        if s not in maker.sources:maker.sources.append(s)
        if maker.logo_url == profile['logo_url']:
            s = citation_source(db,{'title':'Logo — '+profile['name'],'url':profile['logo_source_url'],'source_type':'image',
                                   'author':profile['logo_author'],'license':profile['logo_license']})
            if s not in maker.sources:maker.sources.append(s)
        report['manufacturer_fields'].append({'manufacturer_id':maker.id,'changes':changes,'source':profile['source']})
    for change in audit:
        if not change['created']:continue
        c = db.get(Computer,change['computer_id'])
        key = next((r['manufacturer']+'|'+r['model_name'] for r in data['records']
                    if scoped_key(r['manufacturer'],r['model_name'])==scoped_key(c.manufacturer.name,c.model_name)),None)
        note = data.get('new_release_notes',{}).get(key)
        if not note:continue
        for rel in c.releases:
            if rel.id in change['release_ids']:
                rel.catalog_details = {**(rel.catalog_details or {}),'commercialization_notes':[note],
                                       'date_evidence':{'kind':'documented_launch','source_ids':[s.id for s in rel.sources]}}
    return report


def correction_guard(db,spec,rule):
    memory = rule.get('imported_memory')
    if memory is None: return engine.legacy_spec(db,spec)
    details = spec.catalog_details or {}
    if verified_spec(db,spec) or not details.get('clean') or details.get('metric') != 'ram.capacity':return False
    if sorted(s.url for s in spec.sources) != memory['source_urls']:return False
    # The editor clears catalog_details on a manual edit. In addition require
    # a surviving original pending text assertion; a similar number alone is
    # insufficient authority to overwrite a local quantity.
    claims = db.scalars(select(ImportClaim).where(ImportClaim.entity=='Specification',
        ImportClaim.target_id==spec.id,ImportClaim.field=='text_value',ImportClaim.status=='pending'))
    return any(any(c.source.url==v['source_url'] and c.value.get('value')==v['value']
                   for v in memory['original_claims']) for c in claims)


def apply(db,path=PACKAGE):
    return engine.apply(db,path,prepare_package=prepare,entity=ENTITY,source_factory=citation_source,
                        post_apply=finish,identity_key=scoped_key,correction_guard=correction_guard)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='Applica; senza opzione mostra solo l’anteprima.')
    args = parser.parse_args()
    from ..main import SessionLocal
    with SessionLocal() as db: result = apply(db) if args.apply else preview(db)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__':main()
