"""pgvector-backed KnowledgeStore — Elephant's production memory.

Same interface as InMemoryKnowledgeStore, but memories live in Postgres
(groovcore.knowledge) and recall runs as a cosine search over pgvector
(`<=>`). Activated at boot when GROOVCORE_DATABASE_URL connects.
"""
import json
from db.client import Database
from knowledge.store import DIMS, KnowledgeStore, Memory, RecallHit, embed


def _vec_literal(vec: list[float]) -> str:
    return "[" + ",".join(f"{v:.6f}" for v in vec) + "]"


class PgKnowledgeStore(KnowledgeStore):
    """Production store — requires a connected Database."""

    def __init__(self, db: Database):
        assert db.connected, "PgKnowledgeStore requires a connected Database"
        self._db = db

    def remember(self, memory: Memory) -> Memory:
        row = self._db.fetchrow(
            """
            insert into groovcore.knowledge (namespace, key, content, embedding, metadata)
            values (%s, %s, %s, %s::vector, %s::jsonb)
            on conflict (namespace, key) do update
              set content = excluded.content,
                  embedding = excluded.embedding,
                  metadata = excluded.metadata
            returning id
            """,
            (memory.namespace, memory.metadata.get("key", memory.content[:64]),
             memory.content, _vec_literal(embed(memory.content)),
             json.dumps(memory.metadata)))
        memory.id = f"mem-{row['id']:06d}"
        return memory

    def recall(self, query: str, k: int = 5,
               namespace: str | None = None) -> list[RecallHit]:
        q = _vec_literal(embed(query))
        if namespace:
            rows = self._db.fetch(
                """
                select id, namespace, content, metadata, created_at,
                       1 - (embedding <=> %s::vector) as score
                from groovcore.knowledge where namespace = %s
                order by embedding <=> %s::vector limit %s
                """, (q, namespace, q, k))
        else:
            rows = self._db.fetch(
                """
                select id, namespace, content, metadata, created_at,
                       1 - (embedding <=> %s::vector) as score
                from groovcore.knowledge
                order by embedding <=> %s::vector limit %s
                """, (q, q, k))
        hits = []
        for r in rows:
            meta = r["metadata"] if isinstance(r["metadata"], dict) else json.loads(r["metadata"] or "{}")
            hits.append(RecallHit(
                memory=Memory(id=f"mem-{r['id']:06d}", namespace=r["namespace"],
                              content=r["content"], metadata=meta,
                              created_at=str(r["created_at"])),
                score=round(float(r["score"]), 4)))
        return hits

    def count(self, namespace: str | None = None) -> int:
        if namespace:
            row = self._db.fetchrow(
                "select count(*) as n from groovcore.knowledge where namespace = %s",
                (namespace,))
        else:
            row = self._db.fetchrow("select count(*) as n from groovcore.knowledge")
        return int(row["n"])
