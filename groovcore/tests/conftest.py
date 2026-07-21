import os
os.environ["GROOVCORE_JWT_SECRET"] = "test-secret-key-for-pytest-only"
os.environ["GROOVCORE_SOVEREIGN_USER"] = "papa-kgosi"
os.environ["GROOVCORE_SOVEREIGN_PASSWORD"] = "test-pass"
os.environ["GROOVCORE_API_KEYS"] = "test-agent-key-123"

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:  # context manager fires lifespan -> court assembles
        yield c


@pytest.fixture(scope="session")
def sovereign_token(client):
    r = client.post("/api/v1/auth/login",
                    json={"username": "papa-kgosi", "password": "test-pass"})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


@pytest.fixture(scope="session")
def auth_headers(sovereign_token):
    return {"Authorization": f"Bearer {sovereign_token}"}


@pytest.fixture(scope="session")
def neo_headers(auth_headers):
    return auth_headers


@pytest.fixture(scope="session")
def council_headers(client):
    from identity.models import Role, User
    from identity.tokens import issue_token
    user = User(username="council-test", role=Role.COUNCIL)
    return {"Authorization": f"Bearer {issue_token(user).access_token}"}
