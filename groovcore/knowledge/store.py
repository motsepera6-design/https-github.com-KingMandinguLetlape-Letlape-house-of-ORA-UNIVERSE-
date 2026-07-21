"""Knowledge Layer — vector memory for the court's recall.

Elephant's NeverForgets tusk lives here: every memory is embedded and
searchable by meaning. Zero-dependency hashing embedder for the core;
the pgvector adapter slots in when Postgres + vector extension are live
(GROOVCORE_DATABASE_URL) — same interface, production scale.
"""
import hashlib
import math
import re
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pydantic import BaseModel, Field

DIMS = 384  # embedding dimensions (hashing trick — deterministic, local)


def embed(text: str) -> list[float]:
    """Deterministic local embedding: L2-normalized hashed token bigrams."""
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    feats = tokens + [f"{a}_{b}" for a, b in zip(tokens, tokens[1:])]
    vec = [0.0] * DIMS
    for feat in feats:
        h = int(hashlib.sha256(feat.encode()).hexdigest(), 16)
        vec[h % DIMS] += 1.0 if (h >> 8) % 2 == 0 else -1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class Memory(BaseModel):
    id: str = ""
    namespace: str = "court"          # elephant, kgosi-tau, kamara, treasury…
    content: str
    metadata: dict = Field(default_factory=dict)
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat())


class RecallHit(BaseModel):
    memory: Memory
    score: float                      # cosine similarity 0..1


class KnowledgeStore(ABC):
    @abstractmethod
    def remember(self, memory: Memory) -> Memory: ...
    @abstractmethod
    def recall(self, query: str, k: int = 5,
               namespace: str | None = None) -> list[RecallHit]: ...
    @abstractmethod
    def count(self, namespace: str | None = None) -> int: ...


class InMemoryKnowledgeStore(KnowledgeStore):
    """Dev/test store — full cosine search over local embeddings."""

    def __init__(self):
        self._docs: list[tuple[Memory, list[float]]] = []
        self._seq = 0

    def remember(self, memory: Memory) -> Memory:
        self._seq += 1
        memory.id = f"mem-{self._seq:06d}"
        self._docs.append((memory, embed(memory.content)))
        return memory

    def recall(self, query: str, k: int = 5,
               namespace: str | None = None) -> list[RecallHit]:
        q = embed(query)
        hits = []
        for memory, vec in self._docs:
            if namespace and memory.namespace != namespace:
                continue
            hits.append(RecallHit(memory=memory, score=round(cosine(q, vec), 4)))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]

    def count(self, namespace: str | None = None) -> int:
        if not namespace:
            return len(self._docs)
        return sum(1 for m, _ in self._docs if m.namespace == namespace)


_store: KnowledgeStore | None = None


def get_store() -> KnowledgeStore:
    global _store
    if _store is None:
        _store = InMemoryKnowledgeStore()
    return _store


def set_store(store: KnowledgeStore) -> None:
    """Swap the active store (pgvector in prod, memory in dev)."""
    global _store
    _store = store


def reset_store() -> None:
    global _store
    _store = None
