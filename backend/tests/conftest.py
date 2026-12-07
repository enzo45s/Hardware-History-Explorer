"""Isolated databases: never run tests against development or production data."""
import os
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from sqlalchemy.engine import make_url

_test_files = TemporaryDirectory(prefix='hhe-tests-')
_test_url = os.getenv('HHE_TEST_DATABASE_URL', f'sqlite:///{_test_files.name}/tests.db')
if make_url(_test_url).get_backend_name() != 'sqlite' and not make_url(_test_url).database.endswith('_test'):
    raise RuntimeError('HHE_TEST_DATABASE_URL must use a dedicated database ending in _test')
os.environ['DATABASE_URL'] = _test_url
os.environ['UPLOAD_DIR'] = str(Path(_test_files.name) / 'uploads')
os.environ['HHE_CATALOG_AUTOLOAD'] = '0'  # Never load the published catalog into synthetic unit tests.

from app.main import Base, app, engine, UPLOAD_DIR  # noqa: E402
from migrations.retire_admin_tools import migrate as retire_admin_tools
from fastapi.testclient import TestClient  # noqa: E402
import app.main as app_module
from demo_catalog import seed as demo_seed

# Only test processes install demo data. The real application has no demo
# seed module/hook. Existing no_seed fixtures control this test helper.
app_module.seed = demo_seed
production_lifespan = app.router.lifespan_context


@asynccontextmanager
async def test_lifespan(application):
    with app_module.SessionLocal() as db:
        app_module.seed(db)
    async with production_lifespan(application):
        yield


app.router.lifespan_context = test_lifespan

# Reusable isolated PostgreSQL test databases may still have the old queue FKs.
retire_admin_tools(engine)


@pytest.fixture(autouse=True)
def isolated_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    for file in UPLOAD_DIR.iterdir():
        file.unlink()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
