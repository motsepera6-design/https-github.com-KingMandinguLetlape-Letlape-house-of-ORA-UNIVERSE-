import pytest
from edge.cloudflare import CloudflareEdge


def fake_transport(method, path, body):
    if path.startswith("/zones?") :
        return {"success": True, "result": [
            {"id": "z1", "name": "xai-cloud.com", "status": "active"}]}
    if path == "/zones/z1/dns_records?per_page=100" and method == "GET":
        return {"success": True, "result": [
            {"id": "r1", "type": "A", "name": "xai-cloud.com",
             "content": "1.2.3.4", "proxied": True}]}
    if path == "/zones/z1/dns_records" and method == "POST":
        return {"success": True, "result": {"id": "r2", **body}}
    if path == "/zones/z1/dns_records/r1" and method == "PUT":
        return {"success": True, "result": {"id": "r1", **body}}
    raise AssertionError(f"unexpected call {method} {path}")


@pytest.fixture()
def edge():
    return CloudflareEdge(transport=fake_transport)


def test_list_zones(edge):
    zones = edge.list_zones()
    assert zones == [{"id": "z1", "name": "xai-cloud.com", "status": "active"}]


def test_zone_id_lookup(edge):
    assert edge.zone_id("xai-cloud.com") == "z1"
    with pytest.raises(KeyError):
        edge.zone_id("unknown.com")


def test_list_dns(edge):
    records = edge.list_dns("xai-cloud.com")
    assert records[0]["content"] == "1.2.3.4"


def test_upsert_updates_existing(edge):
    r = edge.upsert_dns("xai-cloud.com", "A", "xai-cloud.com", "5.6.7.8")
    assert r["id"] == "r1"          # updated, not duplicated
    assert r["content"] == "5.6.7.8"


def test_upsert_creates_new(edge):
    r = edge.upsert_dns("xai-cloud.com", "CNAME", "api", "groovcore.fly.dev")
    assert r["id"] == "r2"
    assert r["name"] == "api.xai-cloud.com"


def test_unconfigured_edge_raises():
    e = CloudflareEdge(transport=None, token="", account_id="")
    # force no token from secrets
    e._call = None
    with pytest.raises(RuntimeError):
        e.list_zones()


def test_edge_status_endpoint(client, auth_headers):
    r = client.get("/api/v1/edge/status", headers=auth_headers)
    assert r.status_code == 200
    assert "cloudflare_configured" in r.json()


def test_edge_requires_auth(client):
    assert client.get("/api/v1/edge/zones").status_code == 401
