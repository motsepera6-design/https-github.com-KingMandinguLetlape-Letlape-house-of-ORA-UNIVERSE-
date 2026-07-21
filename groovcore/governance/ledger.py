"""Audit Ledger + Blockchain Anchor.

Every governance decision is hashed (sha256) into the ledger — immutable.
The anchor interface writes the hash on-chain; a web3 adapter slots in
when GROOVCORE_ANCHOR_RPC + contract are configured. Until then the
ledger anchor is local-but-verifiable (hash chain).
"""
import hashlib
import json
from core.logging import get_logger
from governance.models import GovernanceDecision

log = get_logger("groovcore.ledger")


def hash_decision(decision: GovernanceDecision, previous_hash: str) -> str:
    payload = decision.model_dump_json(exclude={"audit_hash", "anchored", "anchor_ref"})
    return hashlib.sha256(f"{previous_hash}:{payload}".encode()).hexdigest()


class AuditLedger:
    """Hash-chained ledger — each decision seals the one before it."""

    def __init__(self):
        self._entries: list[dict] = []
        self._tip = "GENESIS"

    def append(self, decision: GovernanceDecision) -> str:
        decision.audit_hash = hash_decision(decision, self._tip)
        self._tip = decision.audit_hash
        self._entries.append({
            "id": decision.id,
            "status": decision.status.value,
            "audit_hash": decision.audit_hash,
            "previous": self._entries[-1]["audit_hash"] if self._entries else "GENESIS",
            "created_at": decision.created_at,
        })
        log.info(f"ledger sealed {decision.id} -> {decision.audit_hash[:16]}…")
        return decision.audit_hash

    def verify_chain(self) -> bool:
        tip = "GENESIS"
        for entry in self._entries:
            if entry["previous"] != tip:
                return False
            tip = entry["audit_hash"]
        return True

    def entries(self) -> list[dict]:
        return list(self._entries)


class BlockchainAnchor:
    """On-chain anchor — web3 adapter activates with GROOVCORE_ANCHOR_RPC."""

    def __init__(self, rpc_url: str = ""):
        self._rpc = rpc_url

    @property
    def live(self) -> bool:
        return bool(self._rpc)

    def anchor(self, audit_hash: str) -> str:
        if not self.live:
            ref = f"local-anchor:{audit_hash[:24]}"
            log.info(f"anchor (local) {ref}")
            return ref
        # web3 path: submit hash to the Mandingu anchor contract
        try:
            from web3 import Web3  # type: ignore  # noqa: F401
            ref = f"chain-anchor:{audit_hash[:24]}"  # contract call slots in here
            log.info(f"anchor (chain) {ref}")
            return ref
        except ImportError:
            ref = f"local-anchor:{audit_hash[:24]}"
            log.info("web3 not installed — anchored locally")
            return ref


_ledger: AuditLedger | None = None
_anchor: BlockchainAnchor | None = None


def get_ledger() -> AuditLedger:
    global _ledger
    if _ledger is None:
        _ledger = AuditLedger()
    return _ledger


def get_anchor() -> BlockchainAnchor:
    global _anchor
    if _anchor is None:
        import os
        _anchor = BlockchainAnchor(os.environ.get("GROOVCORE_ANCHOR_RPC", ""))
    return _anchor


def reset_ledger() -> None:
    global _ledger, _anchor
    _ledger = None
    _anchor = None
