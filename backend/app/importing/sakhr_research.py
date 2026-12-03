"""Explicit, offline supplement for existing Sakhr computers; preview by default."""
import argparse
import hashlib
import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ..models import Computer, Configuration
from . import catalog_research as engine
from .catalog_aliases import alias_for
from .catalog_photos import citation_source
from .identity import computer_key
from .normalize import Record, Spec, Citation

PACKAGE = Path(__file__).parent / 'data/sakhr-research-2026-12-v1.json'
ENTITY = 'sakhr_research'
MODELS = {'AX-150', 'AX-170', 'AX-200', 'AX-200M', 'AX-230', 'AX-350',
          'AX-350 II', 'AX-350 II F', 'AX-370', 'AX-500'}


def load(path=PACKAGE):
    from ..main import ImageLinkInput
    raw = Path(path).read_bytes()
    data = json.loads(raw)
    if data['new_models'] or data['renames'] or data.get('manufacturer_profiles'):
        raise ValueError('Il supplemento Sakhr non crea o rinomina entità.')
    keys = set()
    for row in data['records']:
        Record.model_validate(row)
        if row['manufacturer'] != 'Sakhr' or row['model_name'] not in MODELS or row['model_name'] in keys:
            raise ValueError('Modello Sakhr fuori ambito o duplicato.')
        keys.add(row['model_name'])
        if len(row['configurations']) != 1 or row.get('releases') or row.get('sales') or row.get('reviews'):
            raise ValueError('Configurazioni documentali o commercializzazioni non autorizzate.')
        fields = set()
        for spec in row['configurations'][0]['specifications']:
            key = (spec['component_type'], spec['property_name'], spec.get('component_name'))
            if key in fields: raise ValueError('Specifica Sakhr duplicata.')
            fields.add(key)
        for item in [row, *row.get('facts', []), *row['configurations'][0]['specifications']]:
            Citation.model_validate(item['source'])
            if not item['source'].get('url') or not item.get('evidence'):
                raise ValueError('Dato Sakhr privo di fonte o evidenza.')
    if keys != MODELS: raise ValueError('Inventario Sakhr incompleto.')
    for rule in data['corrections']:
        if rule['manufacturer'] != 'Sakhr' or rule['model_name'] not in keys:
            raise ValueError('Rettifica Sakhr fuori ambito.')
        Spec.model_validate(rule['before'])
        if rule['after'] is not None: Spec.model_validate(rule['after'])
        Citation.model_validate(rule['source'])
        if not rule.get('evidence'): raise ValueError('Rettifica senza evidenza.')
    for key, photos in data['photos'].items():
        if key not in {'Sakhr|'+name for name in keys}: raise ValueError('Immagine fuori ambito.')
        for photo in photos:
            ImageLinkInput.model_validate({k:v for k,v in photo.items() if k != 'permission_basis'})
            if not all(photo.get(k) for k in ('permission_basis','author','license_name','source_url')):
                raise ValueError('Immagine senza attribuzione o condizioni.')
    return data, hashlib.sha256(raw).hexdigest()


def prepare(db, path=PACKAGE):
    data, checksum = load(path)
    index = {}
    for c in db.scalars(select(Computer).options(selectinload(Computer.manufacturer),
            selectinload(Computer.configurations).selectinload(Configuration.specifications))):
        index.setdefault(computer_key(c.manufacturer.name, c.model_name), []).append(c)
    selected, skipped = [], []
    for row in data['records']:
        matches = {c.id:c for c in index.get(computer_key('Sakhr', row['model_name']), [])}
        alias = alias_for(db, 'Sakhr', row['model_name'])
        if alias: matches[alias.computer_id] = db.get(Computer, alias.computer_id)
        if len(matches) != 1:
            skipped.append({'model_name':row['model_name'], 'reason':'Scheda assente o ambigua; nessuna creazione o fusione.'})
            continue
        c = next(iter(matches.values()))
        if c.configurations and engine.configuration(c) is None:
            skipped.append({'model_name':row['model_name'], 'reason':'Configurazioni sostanziali multiple senza scheda generale univoca.'})
            continue
        selected.append((row,c))
    return data, checksum, selected, skipped


def preview(db, path=PACKAGE):
    data, checksum, selected, skipped = prepare(db,path)
    return {'version':data['version'], 'checksum':checksum, 'existing_models':len(selected),
            'new_models':[], 'documented_specifications':sum(len(r['configurations'][0]['specifications']) for r,c in selected),
            'selected_photographs':sum(len(data['photos'].get('Sakhr|'+r['model_name'],[])) for r,c in selected),
            'models':[c.model_name for r,c in selected], 'skipped':skipped, 'research':data['research']}


def apply(db, path=PACKAGE):
    return engine.apply(db,path,prepare_package=prepare,entity=ENTITY,source_factory=citation_source)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='Applica; senza opzione mostra l’anteprima di sola lettura.')
    args = parser.parse_args()
    from ..main import SessionLocal
    with SessionLocal() as db: result = apply(db) if args.apply else preview(db)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__': main()
