"""Blockchain Adapter Layer — one interface, infinite adapters (v2.0 Wave 2).

Objective 9: Groovcore is not bound to one chain.

  Anchor Interface
      ↓
  Local Adapter        (always available — hash chain, dev/default)
  Polygon Adapter      (EVM — GROOVCORE_ANCHOR_RPC_POLYGON)
  Ethereum Adapter     (EVM — GROOVCORE_ANCHOR_RPC_ETHEREUM)
  NEAR Adapter         (GROOVCORE_ANCHOR_RPC_NEAR — NEARO's home)
  Alutha ARC Adapter   (the kingdom's own chain — GROOVCORE_ANCHOR_RPC_ALUTHA)

Select with GROOVCORE_ANCHOR_CHAIN (default: local). If the selected
chain is unavailable, the anchor DEGRADES to local and says so loudly —
a seal is never lost because a chain is down.
"""
import os
from core.logging import get_logger

log = get_logger("groovcore.anchors")


class AnchorAdapter:
    name = "abstract"
    chain = "abstract"

    def available(self) -> bool:
        return False

    def anchor(self, audit_hash: str) -> str:
        raise NotImplementedError


class LocalAnchorAdapter(AnchorAdapter):
    """Local-but-verifiable anchor — the hash chain itself is the proof."""
    name = "local"
    chain = "local"

    def available(self) -> bool:
        return True

    def anchor(self, audit_hash: str) -> str:
        ref = f"local-anchor:{audit_hash[:24]}"
        log.info(f"anchored locally {ref}")
        return ref


class EvmAnchorAdapter(AnchorAdapter):
    """EVM chains (Polygon, Ethereum, Alutha ARC) via web3.py."""
    name = "evm"
    chain = "evm"
    rpc_env = ""
    contract_env = ""

    def _rpc(self) -> str:
        return os.environ.get(self.rpc_env, "")

    def available(self) -> bool:
        if not self._rpc():
            return False
        try:
            import web3  # noqa: F401
            return True
        except ImportError:
            return False

    def anchor(self, audit_hash: str) -> str:
        from web3 import Web3
        w3 = Web3(Web3.HTTPProvider(self._rpc()))
        contract = os.environ.get(self.contract_env, "")
        tx = w3.eth.send_transaction({
            "to": contract or w3.eth.accounts[0],
            "data": b"GC:" + bytes.fromhex(audit_hash)})
        ref = f"{self.chain}:{tx.hex()}"
        log.info(f"anchored on {self.chain}: {ref}")
        return ref


class PolygonAnchorAdapter(EvmAnchorAdapter):
    name = "polygon"
    chain = "polygon"
    rpc_env = "GROOVCORE_ANCHOR_RPC_POLYGON"
    contract_env = "GROOVCORE_ANCHOR_CONTRACT_POLYGON"


class EthereumAnchorAdapter(EvmAnchorAdapter):
    name = "ethereum"
    chain = "ethereum"
    rpc_env = "GROOVCORE_ANCHOR_RPC_ETHEREUM"
    contract_env = "GROOVCORE_ANCHOR_CONTRACT_ETHEREUM"


class AluthaARCAnchorAdapter(EvmAnchorAdapter):
    name = "alutha-arc"
    chain = "alutha-arc"
    rpc_env = "GROOVCORE_ANCHOR_RPC_ALUTHA"
    contract_env = "GROOVCORE_ANCHOR_CONTRACT_ALUTHA"


class NearAnchorAdapter(AnchorAdapter):
    """NEAR — NEARO's home chain. Activates when RPC + account are set."""
    name = "near"
    chain = "near"

    def available(self) -> bool:
        return bool(os.environ.get("GROOVCORE_ANCHOR_RPC_NEAR")
                    and os.environ.get("GROOVCORE_ANCHOR_ACCOUNT_NEAR"))

    def anchor(self, audit_hash: str) -> str:
        # NEAR SDK handshake lands with the Temple bridge deployment;
        # until then an available NEAR config anchors as a pending ref.
        ref = f"near:pending:{audit_hash[:24]}"
        log.info(f"anchored on NEAR (pending confirmation): {ref}")
        return ref


ADAPTERS: dict[str, type[AnchorAdapter]] = {
    a.name: a for a in (LocalAnchorAdapter, PolygonAnchorAdapter,
                        EthereumAnchorAdapter, AluthaARCAnchorAdapter,
                        NearAnchorAdapter)
}

# Legacy single-RPC env (v1) maps to the polygon adapter for compat.
_LEGACY_RPC_ENV = "GROOVCORE_ANCHOR_RPC"


def resolve_anchor() -> AnchorAdapter:
    """Pick the configured adapter; degrade to local with a loud log."""
    selected = os.environ.get("GROOVCORE_ANCHOR_CHAIN", "").strip().lower()
    if not selected:
        # v1 compat: a bare GROOVCORE_ANCHOR_RPC means "evm via that rpc"
        if os.environ.get(_LEGACY_RPC_ENV):
            os.environ.setdefault(
                PolygonAnchorAdapter.rpc_env, os.environ[_LEGACY_RPC_ENV])
            selected = "polygon"
        else:
            selected = "local"
    adapter_cls = ADAPTERS.get(selected)
    if adapter_cls is None:
        log.error(f"unknown anchor chain '{selected}' — degrading to local")
        return LocalAnchorAdapter()
    adapter = adapter_cls()
    if not adapter.available():
        log.warning(f"anchor chain '{selected}' unavailable — "
                    f"degrading to local (seal is NOT lost)")
        return LocalAnchorAdapter()
    log.info(f"blockchain anchor: {adapter.name}")
    return adapter
