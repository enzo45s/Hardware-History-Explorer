"""Preview/apply an audited correction of CPU identities in primary tables.

No HTTP calls, presentation overrides, guessed clocks or new historical facts.
Apply also enables the same physical correction for subsequent catalog writes.
"""
from copy import deepcopy
import argparse
import json
import re
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from .models import Specification, Configuration, CatalogDirty, spec_source
from .import_models import CatalogReconciliation
from .cpu_names import normalize_cpu, identity_key, BRAND_RE
from .importing.vocabulary import normalize_spec, spec_values
from .catalog_display import specification_display

VERSION = 'hhe-cpu-identities-v1'


def enabled(db):
    return db.scalar(select(CatalogReconciliation.id).where(
        CatalogReconciliation.entity == 'cpu_cleanup').limit(1)) is not None


def inventory(db, computer_ids=None):
    query = select(Specification).join(Configuration).order_by(Specification.id).options(selectinload(Specification.sources))
    if computer_ids is not None:
        query = query.where(Configuration.computer_id.in_(computer_ids))
    models = []
    for spec in db.scalars(query):
        values = normalize_spec(spec_values(spec))
        values.update(specification_display(values))
        if values['component_type'] != 'CPU' or not re.fullmatch(r'Modello(?: \(.+\))?', values['property_name'], re.I):
            continue
        # A numeric part number is allowed; a numeric quantity with a unit is
        # not enough evidence to identify a processor.
        value = spec.text_value
        if value is None and spec.numeric_value is not None and not spec.unit:
            value = format(spec.numeric_value, '.15g')
        parsed = normalize_cpu(value)
        models.append((spec, values, parsed))
    return models


def plan(db, computer_ids=None):
    rows = inventory(db, computer_ids)
    brands = {}
    for spec, _, parsed in rows:
        if parsed.unresolved:
            continue
        for token in parsed.model.split(' / '):
            if BRAND_RE.match(token):
                brands.setdefault((spec.configuration_id, identity_key(token)), set()).add(token)
    changes, unresolved = [], []
    for spec, values, parsed in rows:
        cid = spec.configuration.computer_id
        if parsed.unresolved or spec.unit:
            unresolved.append({'specification_id': spec.id, 'computer_id': cid,
                'value': spec.text_value, 'numeric_value': spec.numeric_value, 'unit': spec.unit})
            continue
        tokens, qualifications = [], []
        for token in parsed.model.split(' / '):
            options = brands.get((spec.configuration_id, identity_key(token)), set())
            if not BRAND_RE.match(token) and len(options) == 1:
                qualified = next(iter(options))
                supporting = [s.id for s, _, p in rows if s.configuration_id == spec.configuration_id
                    and not p.unresolved and qualified in p.model.split(' / ')]
                qualifications.append({'identifier': token, 'model': qualified, 'supporting_specification_ids': supporting})
                token = qualified
            if token not in tokens:
                tokens.append(token)
        model = ' / '.join(tokens)
        if model == spec.text_value and not parsed.details:
            continue
        suffix = values['property_name'][len('Modello'):]
        changes.append({'specification_id': spec.id, 'computer_id': cid,
            'configuration_id': spec.configuration_id, 'before': spec.text_value,
            'after': model, 'qualifications': qualifications,
            'details': [{'property_name': prop + suffix, 'text_value': value} for prop, value in parsed.details]})
    return {'version': VERSION, 'examined': len(rows), 'changed': len(changes),
        'computers': len({c['computer_id'] for c in changes}),
        'details': sum(len(c['details']) for c in changes), 'unresolved': unresolved, 'changes': changes}


def write_pending(db, computer_ids=None, *, activate=False):
    """Caller holds catalog lock; all changes belong to its transaction."""
    from .catalog_cleanup import lock_primary_rows
    lock_primary_rows(db, computer_ids)
    report = plan(db, computer_ids)
    report['added_specifications'] = 0
    activate = activate and not enabled(db)
    if not report['changed'] and not activate:
        return report
    originals = []
    added = []
    for change in report['changes']:
        spec = db.get(Specification, change['specification_id'])
        links = [dict(r._mapping) for r in db.execute(select(spec_source).where(spec_source.c.target_id == spec.id))]
        originals.append({'id': spec.id, 'configuration_id': spec.configuration_id,
            **deepcopy(spec_values(spec)), 'catalog_details': deepcopy(spec.catalog_details), 'source_links': links})
        for qualification in change['qualifications']:
            for support in db.execute(select(spec_source).where(
                spec_source.c.target_id.in_(qualification['supporting_specification_ids']))):
                if db.execute(select(spec_source.c.source_id).where(
                    spec_source.c.target_id == spec.id, spec_source.c.source_id == support.source_id)).first() is None:
                    db.execute(spec_source.insert().values(target_id=spec.id, source_id=support.source_id,
                        verification_status='pending', evidence='Identità CPU documentata nella stessa configurazione: ' + qualification['model']))
        spec.text_value = change['after']
        spec.numeric_value = None
        spec.unit = None
        for detail in change['details']:
            # Keep role and configuration; never put an optional second CPU
            # into the primary Model assertion or another system's sheet.
            target = next((s for s in spec.configuration.specifications
                if s.component_type == 'CPU' and s.component_name == spec.component_name
                and s.property_name == detail['property_name'] and s.text_value == detail['text_value']
                and s.numeric_value is None and s.unit is None), None)
            if target is None:
                target = Specification(component_type='CPU', component_name=spec.component_name,
                    **detail, catalog_details=deepcopy(spec.catalog_details or {}))
                spec.configuration.specifications.append(target)
                db.flush()
                added.append(target.id)
            for link in links:
                if db.execute(select(spec_source.c.source_id).where(
                    spec_source.c.target_id == target.id, spec_source.c.source_id == link['source_id'])).first() is None:
                    db.execute(spec_source.insert().values(target_id=target.id, source_id=link['source_id'],
                        verification_status='pending', evidence='Estratto dal campo CPU · Modello: ' + str(change['before'])))
        # Existing invalidation triggers cover production databases. Explicit
        # queuing also makes the CLI work on older databases without triggers.
        dirty = db.get(CatalogDirty, change['computer_id'])
        if dirty is None:
            db.add(CatalogDirty(computer_id=change['computer_id'], generation=1))
    db.add(CatalogReconciliation(entity='cpu_cleanup', source_id=0, target_id=0,
        note='Normalizzazione fisica delle identità CPU; frequenze e contesto conservati separatamente.',
        snapshot={'version': VERSION, 'enabled': True, 'originals': originals,
            'changes': report['changes'], 'added_specifications': added}))
    db.flush()
    report['added_specifications'] = len(added)
    return report


def apply(db):
    from .admin import catalog_lock
    from .catalog_store import refresh_pending
    try:
        catalog_lock(db)
        report = write_pending(db, activate=True)
        refresh_pending(db, commit=False, locked=True)
        db.commit()
        return report
    except Exception:
        db.rollback()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='Scrive le rettifiche nel database e abilita la manutenzione CPU.')
    parser.add_argument('--report', type=Path, help='Salva il rapporto completo JSON.')
    args = parser.parse_args()
    from .main import SessionLocal
    with SessionLocal() as db:
        report = apply(db) if args.apply else plan(db)
    if args.report:
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'changes'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
