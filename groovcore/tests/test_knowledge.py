import pytest
from knowledge.store import InMemoryKnowledgeStore, Memory, embed, cosine


@pytest.fixture()
def store():
    return InMemoryKnowledgeStore()


def test_embed_is_normalized():
    v = embed("the elephant remembers everything")
    assert abs(sum(x * x for x in v) - 1.0) < 1e-6


def test_similar_text_scores_higher():
    a = embed("sell the ancestral land for quick coin")
    b = embed("selling ancestral land for fast money")
    c = embed("build a school for the children")
    assert cosine(a, b) > cosine(a, c)


def test_remember_and_recall(store):
    store.remember(Memory(content="1899: the land was sold and never came back",
                          namespace="elephant"))
    store.remember(Memory(content="build schools and the children will feed themselves",
                          namespace="elephant"))
    hits = store.recall("what happened when land was sold?")
    assert hits[0].memory.content.startswith("1899")
    assert hits[0].score > 0


def test_namespace_filter(store):
    store.remember(Memory(content="treasury floor is thirty percent", namespace="kgosi-tau"))
    store.remember(Memory(content="the flame memory keeps everything", namespace="kamara"))
    hits = store.recall("treasury floor", namespace="kgosi-tau")
    assert all(h.memory.namespace == "kgosi-tau" for h in hits)


def test_count(store):
    store.remember(Memory(content="a", namespace="x"))
    store.remember(Memory(content="b", namespace="y"))
    assert store.count() == 2
    assert store.count("x") == 1


# ---- API-level ------------------------------------------------------------
def test_knowledge_seeded_at_boot(client, auth_headers):
    r = client.get("/api/v1/knowledge/stats", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["total_memories"] >= 7
    assert r.json()["elephant"] >= 5


def test_elephant_recalls_the_land_precedent(client, auth_headers):
    r = client.get("/api/v1/knowledge/recall",
                   params={"q": "selling ancestral land to outsiders", "namespace": "elephant"},
                   headers=auth_headers)
    assert r.status_code == 200
    hits = r.json()
    assert hits[0]["memory"]["content"].startswith("1899")


def test_remember_via_api(client, auth_headers):
    r = client.post("/api/v1/knowledge/remember", headers=auth_headers,
                    json={"content": "the herd never forgets the drought of the seventh year",
                          "namespace": "elephant"})
    assert r.status_code == 201
    hits = client.get("/api/v1/knowledge/recall",
                      params={"q": "drought of the seventh year"},
                      headers=auth_headers).json()
    assert any("drought" in h["memory"]["content"] for h in hits)


def test_knowledge_requires_auth(client):
    assert client.get("/api/v1/knowledge/stats").status_code == 401
