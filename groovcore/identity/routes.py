"""Identity Service routes — /auth /users /roles /tokens."""
from fastapi import APIRouter, Depends, HTTPException, status
from identity.models import LoginRequest, TokenPair, User, Role
from identity.repository import get_user_repo
from identity.tokens import issue_token
from identity.dependencies import Principal, require, get_principal
from events.bus import get_event_bus
from events.types import Event, EventType

router = APIRouter(tags=["identity"])


@router.post("/auth/login", response_model=TokenPair)
def login(body: LoginRequest):
    repo = get_user_repo()
    user = repo.get(body.username)
    if not user or user.disabled or not repo.verify_password(body.username, body.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid credentials")
    get_event_bus().publish(Event(
        type=EventType.IDENTITY_AUTHENTICATED, source="identity",
        payload={"subject": user.username, "role": user.role.value},
    ))
    return issue_token(user)


@router.get("/users", response_model=list[User])
def list_users(_: Principal = Depends(require("users:read"))):
    return get_user_repo().list_users()


@router.post("/users", response_model=User, status_code=201)
def create_user(user: User, password: str, _: Principal = Depends(require("users:write"))):
    try:
        return get_user_repo().create(user, password)
    except ValueError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.get("/roles")
def list_roles(_: Principal = Depends(require("roles:read"))):
    from identity.models import ROLE_PERMISSIONS
    return {r.value: sorted(p) for r, p in ROLE_PERMISSIONS.items()}


@router.post("/tokens/verify")
def check_token(principal: Principal = Depends(get_principal)):
    return {"valid": True, "subject": principal.subject, "role": principal.role}
