"""Knowledge Layer routes — /knowledge/remember /recall /stats."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from identity.dependencies import Principal, require
from knowledge.store import Memory, RecallHit, get_store

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


class RememberRequest(BaseModel):
    content: str
    namespace: str = "court"
    metadata: dict = {}


@router.post("/remember", response_model=Memory, status_code=201)
def remember(body: RememberRequest, _: Principal = Depends(require("knowledge:write"))):
    return get_store().remember(Memory(
        content=body.content, namespace=body.namespace, metadata=body.metadata))


@router.get("/recall", response_model=list[RecallHit])
def recall(q: str, k: int = 5, namespace: str | None = None,
           _: Principal = Depends(require("knowledge:read"))):
    return get_store().recall(q, k=min(k, 20), namespace=namespace)


@router.get("/stats")
def stats(_: Principal = Depends(require("knowledge:read"))):
    store = get_store()
    return {
        "total_memories": store.count(),
        "elephant": store.count("elephant"),
        "kgosi-tau": store.count("kgosi-tau"),
        "kamara": store.count("kamara"),
        "embedder": "local-hashing-384d (pgvector adapter ready)",
    }
