"""Cloudflare Edge — DNS & zone control for the sovereign domain fleet.

The Cloudflare API is Groovcore's edge: TLS termination, WAF, rate limiting
and DNS for the 21 domains live there. Groovcore commands it from here.

Token doctrine: GROOVCORE_CF_API_TOKEN comes from the secrets manager /
environment — NEVER from the repo. Transport is injectable for tests.
"""
from typing import Any, Callable
import httpx
from core.config import get_settings
from core.logging import get_logger
from security.secrets import get_secrets_backend

log = get_logger("groovcore.edge")

BASE = "https://api.cloudflare.com/client/v4"
Transport = Callable[[str, str, dict | None], dict]


def _httpx_transport(token: str) -> Transport:
    def call(method: str, path: str, body: dict | None) -> dict:
        with httpx.Client(timeout=15) as client:
            resp = client.request(
                method, f"{BASE}{path}",
                headers={"Authorization": f"Bearer {token}",
                         "Content-Type": "application/json"},
                json=body)
            data = resp.json()
            if not data.get("success", False):
                raise RuntimeError(f"cloudflare error: {data.get('errors')}")
            return data
    return call


class CloudflareEdge:
    def __init__(self, token: str = "", account_id: str = "",
                 transport: Transport | None = None):
        secrets = get_secrets_backend()
        s = get_settings()
        self._token = (token or secrets.get("GROOVCORE_CF_API_TOKEN")
                       or s.cf_api_token or "")
        self._account = account_id or s.cf_account_id or ""
        self._call = transport or (_httpx_transport(self._token) if self._token else None)

    @property
    def configured(self) -> bool:
        return self._call is not None

    def _require(self) -> None:
        if not self.configured:
            raise RuntimeError("cloudflare not configured — set GROOVCORE_CF_API_TOKEN")

    # ---- zones ---------------------------------------------------------
    def list_zones(self) -> list[dict]:
        self._require()
        data = self._call("GET", "/zones?per_page=50", None)
        return [{"id": z["id"], "name": z["name"], "status": z["status"]}
                for z in data.get("result", [])]

    def zone_id(self, name: str) -> str:
        for z in self.list_zones():
            if z["name"] == name:
                return z["id"]
        raise KeyError(f"zone '{name}' not found in cloudflare account")

    # ---- DNS -------------------------------------------------------------
    def list_dns(self, zone_name: str) -> list[dict]:
        self._require()
        zid = self.zone_id(zone_name)
        data = self._call("GET", f"/zones/{zid}/dns_records?per_page=100", None)
        return [{"id": r["id"], "type": r["type"], "name": r["name"],
                 "content": r["content"], "proxied": r.get("proxied", False)}
                for r in data.get("result", [])]

    def upsert_dns(self, zone_name: str, record_type: str, name: str,
                   content: str, proxied: bool = True) -> dict:
        """Idempotent DNS write — update if the record exists, else create."""
        self._require()
        zid = self.zone_id(zone_name)
        fqdn = name if name.endswith(zone_name) else f"{name}.{zone_name}"
        for r in self.list_dns(zone_name):
            if r["type"] == record_type and r["name"] == fqdn:
                data = self._call("PUT", f"/zones/{zid}/dns_records/{r['id']}", {
                    "type": record_type, "name": fqdn, "content": content,
                    "proxied": proxied})
                log.info(f"dns updated {record_type} {fqdn}")
                return data["result"]
        data = self._call("POST", f"/zones/{zid}/dns_records", {
            "type": record_type, "name": fqdn, "content": content,
            "proxied": proxied})
        log.info(f"dns created {record_type} {fqdn}")
        return data["result"]


_edge: CloudflareEdge | None = None


def get_edge() -> CloudflareEdge:
    global _edge
    if _edge is None:
        _edge = CloudflareEdge()
    return _edge


def reset_edge() -> None:
    global _edge
    _edge = None
