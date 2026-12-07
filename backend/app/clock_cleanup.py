"""Physical, audited selection of one documented clock per CPU/configuration.

CLI defaults to read-only preview. Apply enables the same policy for future
catalog writes; alternative values and their provenance live only in audit.
Video refresh, external clocks and separate processors are different metrics.
"""
import argparse
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import re
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from .models import Specification, Configuration, Computer, CatalogDirty, spec_source
from .import_models import CatalogReconciliation, ImportClaim, ArchiveReset
from .importing.vocabulary import normalize_spec, spec_values
from .catalog_display import specification_display
from .clock_values import clocks, clock_property, market_rank, near

VERSION = 'hhe-clock-selection-v1'
RULES_PATH = Path(__file__).parent / 'importing/data/clock-selections-v1.json'


def enabled(db):
    return db.scalar(select(CatalogReconciliation.id).where(CatalogReconciliation.entity == 'clock_cleanup').limit(1)) is not None


def view(spec):
    value = normalize_spec(spec_values(spec))
    return {**value, **specification_display(value)}


def cpu_role(spec, named, rows):
    suffix = clock_property(view(spec)['property_name'])
    if suffix:
        return suffix.strip().casefold()
    role = (spec.component_name or '').strip().casefold()
    if role in ('cpu', 'maincpu', 'main-cpu'):
        role = ''
    if len(named) <= 1:
        return ''
    if role:
        return role
    # A generic duplicate may describe one of two actual processors. Match
    # its value before assigning a role, never erase the other processor.
    values = clocks(spec.numeric_value, spec.text_value, spec.unit)
    matches = {r.component_name.casefold() for r in rows if r.component_name and any(
        abs(a.mhz-b.mhz)/max(a.mhz,b.mhz)<0.03 for a in values
        for b in clocks(r.numeric_value,r.text_value,r.unit))}
    return sorted(matches)[0] if matches else ''


def claims_by_source(db, ids):
    result = defaultdict(list)
    units = {}
    claims = list(db.scalars(select(ImportClaim).where(ImportClaim.entity == 'Specification',
        ImportClaim.target_id.in_(ids), ImportClaim.field.in_(['numeric_value','text_value','unit','quantity']),
        ImportClaim.status.notin_(['rejected','conflict']))))
    for c in claims:
        if c.field == 'unit':
            units[(c.target_id,c.source_id)] = c.value.get('value')
    for c in claims:
        key = (c.target_id,c.source_id)
        if c.field == 'quantity':
            result[key] += clocks(c.value.get('numeric_value'),c.value.get('text_value'),c.value.get('unit'))
        elif c.field == 'numeric_value':
            result[key] += clocks(c.value.get('value'),None,units.get(key))
        elif c.field == 'text_value':
            result[key] += clocks(None,c.value.get('value'),units.get(key))
    return result


def previous_choices(db):
    result = {}
    cutoff = db.scalar(select(ArchiveReset.reconciliation_cutoff).order_by(ArchiveReset.id.desc()).limit(1)) or 0
    for audit in db.scalars(select(CatalogReconciliation).where(
        CatalogReconciliation.entity == 'clock_cleanup',CatalogReconciliation.id>cutoff).order_by(CatalogReconciliation.id.desc())):
        for row in audit.snapshot.get('changes',[]):
            result.setdefault(row['target_id'], row)
    return result


def plan(db, computer_ids=None):
    from .catalog_store import digest
    query = select(Configuration).order_by(Configuration.id).options(
        selectinload(Configuration.computer).selectinload(Computer.manufacturer),
        selectinload(Configuration.specifications).selectinload(Specification.sources))
    if computer_ids is not None:
        query = query.where(Configuration.computer_id.in_(computer_ids))
    configs = list(db.scalars(query))
    all_specs = [s for c in configs for s in c.specifications if view(s)['component_type']=='CPU'
        and clock_property(view(s)['property_name']) is not None]
    claims = claims_by_source(db,[s.id for s in all_specs])
    links = {(r.target_id,r.source_id):dict(r._mapping) for r in db.execute(
        select(spec_source).where(spec_source.c.target_id.in_([s.id for s in all_specs])))}
    previous = previous_choices(db)
    rules = json.loads(RULES_PATH.read_text())['selections']
    changes, unresolved = [], []
    for cfg in configs:
        rows = [s for s in cfg.specifications if s in all_specs]
        named = {s.component_name.casefold() for s in rows if s.component_name
            and s.component_name.casefold() not in ('maincpu','cpu','main-cpu')
            and not clock_property(view(s)['property_name'])}
        groups = defaultdict(list)
        for s in rows:
            groups[cpu_role(s,named,rows)].append(s)
        for role, members in groups.items():
            members.sort(key=lambda s:s.id)
            candidates = []
            unreadable = []
            for s in members:
                parsed = clocks(s.numeric_value,s.text_value,s.unit)
                if not parsed:
                    unreadable.append(s.id)
                for position, c in enumerate(parsed):
                    supporting = [source for source in s.sources
                        if not claims.get((s.id,source.id)) or any(near(c.mhz,old.mhz) for old in claims[(s.id,source.id)])]
                    # Source titles may label a specific alternative only when
                    # its original quantity claim matches this numeric value.
                    labels = [source.title for source in supporting
                        if len(parsed)==1 or claims.get((s.id,source.id))]
                    candidates.append({'mhz':c.mhz,'label':' '.join([c.label,*labels]),'market_labels':[c.label,*labels],'specification_id':s.id,
                        'source_ids':[source.id for source in supporting], 'position':position,
                        'verified':any(links[(s.id,source.id)]['verification_status']=='verified' for source in supporting)})
            if unreadable or not candidates:
                unresolved.append({'configuration_id':cfg.id,'computer_id':cfg.computer_id,
                    'specification_ids':unreadable or [s.id for s in members],'reason':'Frequenza senza quantità/unità interpretabile; gruppo conservato integralmente.'})
                continue
            anchor = next((s for s in members if view(s)['property_name']=='Frequenza'), members[0])
            prior = previous.get(anchor.id)
            retained = prior if prior and prior['target_fingerprint']==digest(spec_values(anchor)) else None
            rule = next((r for r in rules if r['manufacturer']==cfg.computer.manufacturer.name
                and r['model']==cfg.computer.model_name and not role),None)
            if rule and rule.get('source_url'):
                supporting = [s.id for s in cfg.computer.sources if s.url==rule['source_url']]
                if not supporting:
                    rule = None
                elif rule.get('expected_values') and all(any(near(c['mhz'],old) for old in rule['expected_values']) for c in candidates):
                    candidates.append({'mhz':rule['mhz'],'label':'Configurazione documentata del mercato originale',
                        'market_labels':[],
                        'specification_id':anchor.id,'source_ids':supporting,'position':0,'verified':False})
            if rule and not any(near(c['mhz'],rule['mhz']) for c in candidates):
                rule = None  # A research rule never overwrites a different configuration.
            explicit_origin = ''
            model_name = cfg.computer.model_name + ' ' + cfg.variant_name
            for region in ('PAL','NTSC','Japan','USA','UK','Germany','France','Italy'):
                if re.search(r'\b'+region+r'\b',model_name,re.I):
                    explicit_origin = region.casefold(); break

            def rank(c):
                market = max([0,*[market_rank(label,explicit_origin) for label in c['market_labels']]])
                precision_bonus = 0
                # Rounded NTSC labels can identify a more precise existing
                # clock only if exactly one candidate rounds to that label.
                for short in candidates:
                    places = len(str(short['mhz']).partition('.')[2].rstrip('0'))
                    if places>=2 and round(c['mhz'],places)==short['mhz']:
                        matching = {x['mhz'] for x in candidates if round(x['mhz'],places)==short['mhz']}
                        if len(matching)<=2:
                            market = max([market,*[market_rank(label,explicit_origin) for label in short['market_labels']]])
                            if c['mhz']!=short['mhz']:
                                precision_bonus = max(precision_bonus,len(str(c['mhz'])))
                return (c['verified'],bool(retained and near(c['mhz'],retained['mhz'])),
                    bool(rule and near(c['mhz'],rule['mhz'])),market,
                    c['specification_id']==anchor.id and anchor.numeric_value is not None,
                    precision_bonus,-c['position'],-c['specification_id'])

            selected = max(candidates,key=rank)
            quantity = selected['mhz']
            suffix = clock_property(view(anchor)['property_name']) or ''
            after = {**spec_values(anchor),'component_type':'CPU','property_name':'Frequenza'+suffix,
                'numeric_value':quantity,'text_value':None,'unit':'MHz'}
            removed = [s.id for s in members if s.id != anchor.id]
            if not removed and spec_values(anchor)==after:
                continue
            supporting_ids = sorted({sid for c in candidates if near(c['mhz'],quantity) for sid in c['source_ids']})
            if rule and near(quantity,rule['mhz']) and rule.get('source_url'):
                supporting_ids = sorted(set(supporting_ids) | {s.id for s in cfg.computer.sources if s.url==rule['source_url']})
            changes.append({'computer_id':cfg.computer_id,'model':cfg.computer.model_name,'configuration_id':cfg.id,
                'target_id':anchor.id,'role':role,'mhz':quantity,'after':after,'removed_ids':removed,
                'source_ids':supporting_ids,'target_fingerprint':digest(after),
                'reason':'Scelta precedente conservata' if retained else rule['reason'] if rule and near(quantity,rule['mhz'])
                    else 'Mercato documentato / preferenza USA-NTSC' if rank(selected)[3]>0 else 'Primo clock documentato disponibile; scelta editoriale, non attestazione del modello base',
                'candidates':candidates})
    return {'version':VERSION,'examined':len(all_specs),'changed':len(changes),
        'computers':len({c['computer_id'] for c in changes}),
        'removed':sum(len(c['removed_ids']) for c in changes),'unresolved':unresolved,'changes':changes}


def write_pending(db, computer_ids=None, *, activate=False):
    from .catalog_cleanup import lock_primary_rows, snapshot
    from .catalog_store import digest
    lock_primary_rows(db,computer_ids)
    report = plan(db,computer_ids)
    activate = activate and not enabled(db)
    if not report['changed'] and not activate:
        return report
    archive = {}
    for change in report['changes']:
        cid = change['computer_id']
        if cid not in archive:
            computer = db.get(Computer,cid)
            archive[cid] = {'computer_id':cid,'original':snapshot(db,computer),'claim_targets':[],
                'target_fingerprints':{},'release_fingerprints':{},
                'redirects':{'Configuration':{c.id:c.id for c in computer.configurations},'Specification':{},'Release':{r.id:r.id for r in computer.releases}}}
        event = archive[cid]
        target = db.get(Specification,change['target_id'])
        for key,value in change['after'].items():
            setattr(target,key,value)
        # Preserve evidence/status only from assertions actually supporting the
        # selected value. PAL-only citations stay in the archived originals.
        originals = event['original']['specification_sources']
        ids = [target.id,*change['removed_ids']]
        for source_id in change['source_ids']:
            old_links = [r for r in originals if r['target_id'] in ids and r['source_id']==source_id]
            if not old_links:
                db.execute(spec_source.insert().values(target_id=target.id,source_id=source_id,
                    verification_status='pending',evidence=change['reason']))
                continue
            if not db.execute(select(spec_source.c.source_id).where(
                spec_source.c.target_id==target.id,spec_source.c.source_id==source_id)).first():
                link = old_links[0]
                db.execute(spec_source.insert().values(**{**link,'target_id':target.id}))
        db.execute(delete(spec_source).where(spec_source.c.target_id==target.id,
            spec_source.c.source_id.notin_(change['source_ids'])))
        for claim in db.scalars(select(ImportClaim).where(ImportClaim.entity=='Specification',ImportClaim.target_id.in_(change['removed_ids']))):
            event['claim_targets'].append({'id':claim.id,'entity':claim.entity,'target_id':claim.target_id})
            claim.target_id = target.id
        for sid in ids:
            event['redirects']['Specification'][sid] = target.id
        event['target_fingerprints'][target.id] = digest(change['after'])
        # Remove from both SQL and the loaded relationship before maintenance.
        for s in list(target.configuration.specifications):
            if s.id in change['removed_ids']:
                target.configuration.specifications.remove(s)
        if db.get(CatalogDirty,cid) is None:
            db.add(CatalogDirty(computer_id=cid,generation=1))
    db.add(CatalogReconciliation(entity='clock_cleanup',source_id=0,target_id=0,
        note='Un solo clock documentato per CPU/configurazione; alternative e fonti originali archiviate.',
        snapshot={'version':VERSION,'changes':report['changes'],'computers':list(archive.values())}))
    db.flush()
    return report


def apply(db):
    from .admin import catalog_lock
    from .catalog_store import refresh_pending
    try:
        catalog_lock(db)
        # Model cleanup may have extracted clock alternatives in this transaction.
        from .cpu_cleanup import enabled as cpu_enabled, write_pending as clean_cpu
        if cpu_enabled(db):
            clean_cpu(db)
        report = write_pending(db,activate=True)
        refresh_pending(db,commit=False,locked=True)
        db.commit()
        return report
    except Exception:
        db.rollback()
        raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    from .main import SessionLocal
    with SessionLocal() as db:
        result=apply(db) if args.apply else plan(db)
    if args.report:
        args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='changes'},ensure_ascii=False))


if __name__=='__main__':
    main()
