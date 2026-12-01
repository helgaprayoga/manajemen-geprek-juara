import os
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

os.environ["TEST_DB_DIR"] = tempfile.mkdtemp(prefix="geprek-test-")
os.environ["SCHEDULER_ENABLED"] = "0"

import pytest  # noqa: E402

from app import create_app  # noqa: E402
from app.core.db import db  # noqa: E402
from seeds import seed_all  # noqa: E402

SYSTEMS = ("oas", "kms", "mis", "dss", "es", "eis")


@pytest.fixture()
def app():
    application = create_app("testing")
    with application.app_context():
        db.drop_all()
        for system in SYSTEMS:
            db.drop_all(bind_key=system)
        db.create_all()
        for system in SYSTEMS:
            db.create_all(bind_key=system)
        seed_all()
        yield application
        db.session.remove()
        db.drop_all()
        for system in SYSTEMS:
            db.drop_all(bind_key=system)


@pytest.fixture()
def client(app):
    return app.test_client()


def _login(client, email, password="Geprek123!"):
    response = client.post(
        "/api/v1/auth/staff/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.json
    return {"Authorization": f"Bearer {response.json['access_token']}"}


@pytest.fixture()
def owner_headers(client):
    return _login(client, "owner@geprekjuara.test")


@pytest.fixture()
def admin_pusat_headers(client):
    return _login(client, "admin.pusat@geprekjuara.test")


@pytest.fixture()
def kasir_headers(client):
    return _login(client, "kasir@geprekjuara.test")


@pytest.fixture()
def area_manager_headers(client):
    return _login(client, "area.manager@geprekjuara.test")


@pytest.fixture()
def store_manager_headers(client):
    return _login(client, "store.manager@geprekjuara.test")
