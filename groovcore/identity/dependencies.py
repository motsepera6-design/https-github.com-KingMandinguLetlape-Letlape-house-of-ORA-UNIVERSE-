"""FastAPI dependencies — authenticate (JWT or API key) + RBAC guard."""
from fastapi import Depends, Header, HTTPException, status
from identity.models import Role, ROLE_PERMISSIONS
from identity.tokens import verify_token, verify_api_key

UNAUTH = status.HTTP_401_UNAUTHORIZED
FORBID = status.HTTP_403_FORBIDDEN


class Principal:
    def __init__(self, subject: str, role: Role):
        self.subject = subject
        self.role = role

    def can(self, permission: str) -> bool:
        perms = ROLE_PERMISSIONS.get(self.role, set())
        return "*" in perms or permission in perms


def get_principal(
    authorization: str | None = Header(default=None),
    x_api_key: str | None = Header(default=None),
) -> Principal:
    if x_api_key and verify_api_key(x_api_key):
        return Principal(subject=f"apikey:{x_api_key[:6]}…", role=Role.AGENT)
    if authorization and authorization.lower().startswith("bearer "):
        claims = verify_token(authorization.split(" ", 1)[1])
        if claims:
            return Principal(subject=claims["sub"], role=Role(claims["role"]))
    raise HTTPException(UNAUTH, "valid bearer token or API key required")


def require(permission: str):
    def guard(principal: Principal = Depends(get_principal)) -> Principal:
        if not principal.can(permission):
            raise HTTPException(FORBID, f"permission '{permission}' denied for role {principal.role}")
        return principal
    return guard
