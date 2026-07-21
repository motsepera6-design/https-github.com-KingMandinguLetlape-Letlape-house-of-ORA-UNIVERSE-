def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "online"


def test_login_issues_jwt(client, sovereign_token):
    assert sovereign_token.count(".") == 2  # JWT structure


def test_login_rejects_bad_password(client):
    r = client.post("/api/v1/auth/login",
                    json={"username": "papa-kgosi", "password": "wrong"})
    assert r.status_code == 401


def test_users_requires_auth(client):
    assert client.get("/api/v1/users").status_code == 401


def test_neo_role_can_list_users(client, auth_headers):
    r = client.get("/api/v1/users", headers=auth_headers)
    assert r.status_code == 200
    assert any(u["username"] == "papa-kgosi" for u in r.json())


def test_roles_endpoint(client, auth_headers):
    r = client.get("/api/v1/roles", headers=auth_headers)
    assert r.status_code == 200
    assert "NEO" in r.json()


def test_api_key_grants_agent_role(client):
    r = client.post("/api/v1/tokens/verify", headers={"X-API-Key": "test-agent-key-123"})
    assert r.status_code == 200
    assert r.json()["role"] == "AGENT"


def test_agent_role_forbidden_from_users(client):
    r = client.get("/api/v1/users", headers={"X-API-Key": "test-agent-key-123"})
    assert r.status_code == 403
