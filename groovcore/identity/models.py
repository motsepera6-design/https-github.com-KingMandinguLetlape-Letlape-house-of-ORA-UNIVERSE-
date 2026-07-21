"""Identity domain models — roles aligned with Mandingu hierarchy."""
from enum import StrEnum
from pydantic import BaseModel


class Role(StrEnum):
    NEO = "NEO"            # sovereign — all permissions
    COUNCIL = "COUNCIL"    # council-level governance
    AGENT = "AGENT"        # beast/agent service accounts
    EXTERNAL = "EXTERNAL"  # read-only external integrations


ROLE_PERMISSIONS: dict[Role, set[str]] = {
    Role.NEO: {"*"},
    Role.COUNCIL: {
        "agents:read", "agents:task",
        "governance:propose", "governance:read",
        "workflows:read", "workflows:run",
        "events:read", "edge:read", "knowledge:read", "knowledge:write",
        "platform:read", "temple:invoke", "temple:read", "policies:read",
    },
    Role.AGENT: {"agents:read", "agents:task", "events:read", "events:publish", "knowledge:read", "knowledge:write", "platform:read", "temple:complete"},
    Role.EXTERNAL: {"agents:read", "governance:read"},
}


class User(BaseModel):
    username: str
    role: Role
    disabled: bool = False


class TokenPair(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    role: Role


class LoginRequest(BaseModel):
    username: str
    password: str
