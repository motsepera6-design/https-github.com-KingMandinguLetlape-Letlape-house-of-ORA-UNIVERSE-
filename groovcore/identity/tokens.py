"""JWT issuance & verification + API key auth."""
from datetime import datetime, timedelta, timezone
import jwt
from core.config import get_settings
from identity.models import User, Role, TokenPair

ALGO = "HS256"


def issue_token(user: User) -> TokenPair:
    s = get_settings()
    ttl = s.token_ttl_minutes
    now = datetime.now(timezone.utc)
    claims = {
        "sub": user.username,
        "role": user.role.value,
        "iss": s.jwt_issuer,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ttl)).timestamp()),
    }
    token = jwt.encode(claims, s.jwt_secret, algorithm=ALGO)
    return TokenPair(access_token=token, expires_in=ttl * 60, role=user.role)


def verify_token(token: str) -> dict | None:
    s = get_settings()
    try:
        return jwt.decode(token, s.jwt_secret, algorithms=[ALGO], issuer=s.jwt_issuer)
    except jwt.PyJWTError:
        return None


def verify_api_key(key: str) -> bool:
    return key in get_settings().api_key_set
