"""Conservative, sourced dates for existing catalog cards; called transactionally."""
from copy import deepcopy
import json
from sqlalchemy import select
from ..admin import historical_date
from ..models import Computer, Release, Market, release_source
from ..import_models import ImportClaim, CatalogReconciliation
from .catalog_aliases import alias_for
from .catalog_photos import citation_source
from .engine import stage, reference
from .identity import computer_key
from .ibm_ps_dates import date_text, verified
from .normalize import Citation


def validate(rows):
    seen=set()
    for row in rows:
        k=computer_key(row['manufacturer'],row['model_name'])
        if k in seen: raise ValueError('Data duplicata per lo stesso modello.')
        seen.add(k);Citation.model_validate(row['source'])
        if row.get('announcement_source'): Citation.model_validate(row['announcement_source'])
        if not row.get('evidence') or not row['source'].get('url'): raise ValueError('Data senza fonte o evidenza.')
        if row.get('release_date'): historical_date(row['release_date'])
        if row.get('announcement_date'): historical_date(row['announcement_date'])
        if not (row.get('release_date') or row.get('announcement_date')): raise ValueError('Data assente.')
        if row.get('date_kind','documented_launch') not in {'documented_launch','documented_production','documented_marketing','documented_presentation'}:
            raise ValueError('Ambito della data non documentato.')


def plan(db,rows):
    validate(rows)
    index={}
    for c in db.scalars(select(Computer)):
        index.setdefault(computer_key(c.manufacturer.name,c.model_name),[]).append(c)
    actions=[];preserved=[];skipped=[];conflicts=[]
    for row in rows:
        matches={c.id:c for c in index.get(computer_key(row['manufacturer'],row['model_name']),[])}
        alias=alias_for(db,row['manufacturer'],row['model_name'])
        if alias: matches[alias.computer_id]=db.get(Computer,alias.computer_id)
        if len(matches)!=1:
            skipped.append({'manufacturer':row['manufacturer'],'model_name':row['model_name'],'reason':'Scheda assente o ambigua.'});continue
        c=next(iter(matches.values()))
        announcement=row.get('announcement_date')
        if announcement:
            old=date_text(c,'announcement_date')
            if not verified(db,'Computer',c.id,'announcement_date') and (old is None or announcement.startswith(old+'-')):
                actions.append((row,c,c,'announcement_date',announcement))
        desired=row.get('release_date')
        if not desired:continue
        if not c.releases:actions.append((row,c,None,'release_date',desired));continue
        for rel in c.releases:
            details=rel.catalog_details or {};old=date_text(rel,'release_date')
            protected=details.get('date_manual') or verified(db,'Release',rel.id,'release_date') or (old and db.scalar(
                select(release_source.c.source_id).where(release_source.c.target_id==rel.id,release_source.c.verification_status=='verified').limit(1)) is not None)
            scope=details.get('model_variant') or details.get('display_model_variant')
            if protected or scope:
                preserved.append({'model_name':c.model_name,'release_id':rel.id,'reason':'Data curata/verificata o allestimento specifico.'});continue
            legacy=details.get('date_evidence',{}).get('kind')=='reference'
            # Editing a reference date does not make the curator's new date legacy.
            reference_dates=details.get('reference_dates',[])
            if legacy and old and reference_dates and old not in reference_dates:
                preserved.append({'model_name':c.model_name,'release_id':rel.id,'reason':'Data modificata rispetto al riferimento originale.'});continue
            if old and not legacy and old!=desired and not desired.startswith(old+'-'):
                if not old.startswith(desired+'-'):
                    conflicts.append((row,c,rel,desired))
                continue
            if old==desired and not legacy:continue
            if rel.discontinuation_date and historical_date(desired)[0]>rel.discontinuation_date:
                preserved.append({'model_name':c.model_name,'release_id':rel.id,'reason':'Data incompatibile con la dismissione.'});continue
            actions.append((row,c,rel,'release_date',desired))
    return actions,preserved,skipped,conflicts


def preview(db,rows):
    actions,preserved,skipped,conflicts=plan(db,rows)
    return {'models_with_dates':len(rows),'dates_to_update':len(actions),'models_to_update':len({c.id for r,c,t,f,v in actions}),
            'preserved':preserved,'skipped':skipped,'conflicts':[{'model_name':c.model_name,'release_id':t.id,'retained':date_text(t,'release_date'),'incoming':v} for r,c,t,v in conflicts]}


def apply(db,rows,version):
    # The caller owns the catalog lock, final cache refresh, commit and rollback.
    actions,preserved,skipped,conflicts=plan(db,rows)
    report={'dates_updated':0,'announcement_dates':0,'release_rows_created':0,'preserved':preserved,'skipped':skipped,'conflicts':[]}
    if not actions and not conflicts:return report
    selected={c.id:(r,c) for r,c,t,f,v in actions}
    selected.update({c.id:(r,c) for r,c,t,v in conflicts})
    job=stage(db,'manual','catalog-chronology.json','json',json.dumps(rows,ensure_ascii=False).encode(),
        records=[{'manufacturer':r['manufacturer'],'model_name':r['model_name'],'source':r['source'],'evidence':r['evidence']} for r,c in selected.values()],
        options={'upload':True,'existing_only':True,'catalog_chronology':version},commit=False)
    if any(row.status=='invalid' for row in job.rows): raise ValueError('Cronologia non valida; nessuna modifica salvata.')
    imported={c.id:row for row,(r,c) in zip(job.rows,selected.values())};changes=[]
    for row,c,target,field,value in actions:
        ir=imported[c.id];ir.computer_id=c.id;ir.status='updated';ir.error=None
        citation=row.get('announcement_source',row['source']) if field=='announcement_date' else row['source']
        evidence=row.get('announcement_evidence',row['evidence']) if field=='announcement_date' else row['evidence']
        s=citation_source(db,citation)
        if s not in c.sources:c.sources.append(s)
        if target is None:
            target=Release(market=reference(db,Market,row.get('market') or 'Mercato non documentato'));c.releases.append(target);db.flush();report['release_rows_created']+=1
        before={'value':date_text(target,field)}
        if field=='release_date':
            before.update(catalog_details=deepcopy(target.catalog_details),price=target.price,currency=target.currency,market_id=target.market_id)
            target.release_date,target.release_precision=historical_date(value)
            if s not in target.sources:target.sources.append(s)
            details=deepcopy(target.catalog_details or {})
            if details.get('date_evidence',{}).get('kind')=='reference' and before['value']:
                details['reference_dates']=sorted(set(details.get('reference_dates',[]))|{before['value']})
            details.update(date_scope='model',date_sources=[s.id],date_evidence={'kind':row.get('date_kind','documented_launch'),'source_ids':[s.id]})
            details.pop('reference_note',None)
            note=row.get('note')
            if target.price is not None:note=' '.join(x for x in [note,'Data documentata del modello; non prova la vendita a questo prezzo nel mercato indicato.'] if x)
            if note:details['commercialization_notes']=list(dict.fromkeys([*details.get('commercialization_notes',[]),note]))
            target.catalog_details=details;report['dates_updated']+=1
        else:
            target.announcement_date,target.announcement_precision=historical_date(value);report['announcement_dates']+=1
        ir.claims.append(ImportClaim(computer_id=c.id,source_id=s.id,entity=type(target).__name__,target_id=target.id,field=field,
            value={'value':getattr(target,field).isoformat(),'precision':getattr(target,field.replace('_date','_precision'))},previous=before,status='pending',estimated=False,evidence=evidence))
        changes.append({'computer_id':c.id,'target_id':target.id,'field':field,'before':before,'after':value,'source':citation})
    for row,c,target,value in conflicts:
        ir=imported[c.id];ir.computer_id=c.id;ir.status='updated';ir.error=None;s=citation_source(db,row['source'])
        ir.claims.append(ImportClaim(computer_id=c.id,source_id=s.id,entity='Release',target_id=target.id,field='release_date',
            value={'value':historical_date(value)[0].isoformat(),'precision':historical_date(value)[1]},previous={'value':date_text(target,'release_date')},
            status='conflict',estimated=False,evidence=row['evidence']))
        report['conflicts'].append({'model_name':c.model_name,'release_id':target.id,'retained':date_text(target,'release_date'),'incoming':value})
    job.status='completed';db.add(CatalogReconciliation(entity='catalog_chronology',source_id=0,target_id=0,note='Date documentate senza modificare importi, valute o mercati.',snapshot={**report,'version':version,'changes':changes}))
    db.flush();report['import_job_id']=job.id
    return report
