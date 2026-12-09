"""Read-only company coverage from the live database; no bundled population."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from .models import Manufacturer
from .source_policy import is_internal_source

FIELDS = ('description','logo_url','country','founded','headquarters','founders','website')


def coverage_report(db):
    rows=[]
    for maker in db.scalars(select(Manufacturer).order_by(Manufacturer.name).options(selectinload(Manufacturer.sources))):
        rows.append({'id':maker.id,'name':maker.name,
            'missing_fields':[field for field in FIELDS if not getattr(maker,field)],
            'sources':[s.url for s in maker.sources if s.url and not is_internal_source(s)]})
    return {'version':'database-v1','manufacturers':rows,'total':len(rows),
        'coverage':{field:sum(field not in r['missing_fields'] for r in rows) for field in FIELDS}}


def create_router(get_db):
    router=APIRouter(prefix='/api/admin/manufacturers',tags=['Produttori'])
    @router.get('/report')
    def report(db:Session=Depends(get_db)):
        return coverage_report(db)
    return router
