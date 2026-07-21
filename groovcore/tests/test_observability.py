def test_prometheus_endpoint_format(client):
    r = client.get("/api/v1/metrics/prometheus")
    assert r.status_code == 200
    body = r.text
    assert "# HELP groovcore_events_total" in body
    assert "# TYPE groovcore_agents gauge" in body
    assert 'groovcore_agents{agent="kgosi-tau",state="online"} 1' in body
    assert "groovcore_governance_decisions_total" in body


def test_prometheus_counts_events(client, auth_headers):
    # an authentication event was published during login
    r = client.get("/api/v1/metrics/prometheus")
    assert 'groovcore_events_total{type="IdentityAuthenticated"}' in r.text
