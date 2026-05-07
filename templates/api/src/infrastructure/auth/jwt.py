"""JWT and refresh token utilities."""
import hashlib
import secrets
from datetime import datetime, timedelta, UTC
from uuid import UUID, uuid4

from jose import JWTError, jwt

from src.domain.exceptions import InvalidTokenError, TokenExpiredError

ALGORITHM = "HS256"


def create_access_token(
    user_id: UUID,
    role: str,
    secret: str,
    ttl_minutes: int = 15,
) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=ttl_minutes),
        "jti": str(uuid4()),
        "type": "access",
    }
    return jwt.encode(payload, secret, algorithm=ALGORITHM)


def decode_access_token(token: str, secret: str) -> dict:
    try:
        payload = jwt.decode(token, secret, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise InvalidTokenError("Wrong token type")
        return payload
    except jwt.ExpiredSignatureError as e:
        raise TokenExpiredError("Access token expired") from e
    except JWTError as e:
        raise InvalidTokenError(f"Invalid token: {e}") from e


def create_refresh_token() -> str:
    """Opaque random token (not JWT)."""
    return secrets.token_urlsafe(48)


def hash_token(token: str) -> str:
    """SHA-256 hash for storing refresh token in DB."""
    return hashlib.sha256(token.encode()).hexdigest()
