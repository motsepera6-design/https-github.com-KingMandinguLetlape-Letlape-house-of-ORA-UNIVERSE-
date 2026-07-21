"""Edge routes — /edge/zones /edge/zones/{zone}/dns."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from identity.dependencies import Principal, require
from edge.cloudflare import get_edge

router = APIRouter(prefix="/edge", tags=["edge"])


class DnsRecord(BaseModel):
    type: str = "CNAME"
    name: str
    content: str
    proxied: bool = True


@router.get("/status")
def edge_status(_: Principal = Depends(require("edge:read"))):
    edge = get_edge()
    return {"cloudflare_configured": edge.configured,
            "note": "token lives in the secrets manager — never in the repo"}


@router.get("/zones")
def zones(_: Principal = Depends(require("edge:read"))):
    try:
        return get_edge().list_zones()
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc


@router.get("/zones/{zone_name}/dns")
def dns_records(zone_name: str, _: Principal = Depends(require("edge:read"))):
    try:
        return get_edge().list_dns(zone_name)
    except (RuntimeError, KeyError) as exc:
        raise HTTPException(404, str(exc)) from exc


@router.put("/zones/{zone_name}/dns", status_code=201)
def upsert_record(zone_name: str, record: DnsRecord,
                  _: Principal = Depends(require("edge:manage"))):
    try:
        return get_edge().upsert_dns(zone_name, record.type, record.name,
                                     record.content, record.proxied)
    except (RuntimeError, KeyError) as exc:
        raise HTTPException(404, str(exc)) from exc
