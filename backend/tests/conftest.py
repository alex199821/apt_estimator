"""Every test runs on a real PostgreSQL: a throwaway database made on the project's server (docker compose up -d db,
port 5434), migrated once, emptied before each test and dropped at the end of the run."""
import uuid

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app import db
from app.store import Store


@pytest.fixture(scope="session")
def database():
    server = make_url(db.url())
    name = f"apt_test_{uuid.uuid4().hex[:8]}"
    admin = create_engine(server.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as c:
            c.execute(text(f'CREATE DATABASE "{name}"'))
    except Exception as e:
        pytest.exit(f"No PostgreSQL for the tests at {server.host}:{server.port} (start it: docker compose up -d db): {e}")
    address = server.set(database=name).render_as_string(hide_password=False)
    db.migrate(address)
    yield address
    with admin.connect() as c:
        c.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
    admin.dispose()


@pytest.fixture
def store(database):
    s = Store(database, migrate=False)
    with s.engine.begin() as c:
        c.execute(text("TRUNCATE quotes, listings, upload_checks, auth_attempts, users RESTART IDENTITY CASCADE"))
    yield s
    s.engine.dispose()


ADVICE = {"can_price": True, "missing_required": [],
          "missing_recommended": [{"item": "outside_photo", "message": "Add a photo of the building from outside."}],
          "found": {"neighbourhood": "Saburtalo"}, "photos": {"sent": 1, "read": 1}, "seconds": 0.1}


@pytest.fixture(autouse=True)
def no_gemini(monkeypatch):
    """No test reaches Gemini: the upload check is stood in for (a test may set its own)."""
    from apartment_estimator import upload_check
    monkeypatch.setattr(upload_check, "check", lambda text, paths, model=None: ADVICE)
