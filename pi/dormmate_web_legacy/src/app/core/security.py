import hashlib
import hmac
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import get_settings
from app.models import User

password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def password_version(user: User) -> str:
    # Bind tokens to the current hash so resets/changes revoke existing tokens.
    return hmac.new(
        get_settings().jwt_secret_key.get_secret_value().encode(),
        user.password_hash.encode(),
        hashlib.sha256,
    ).hexdigest()


def create_access_token(user: User) -> str:
    now = datetime.now(UTC)
    settings = get_settings()
    return jwt.encode(
        {
            "sub": str(user.id),
            "iat": now,
            "exp": now + timedelta(minutes=settings.jwt_access_token_expire_minutes),
            "pwdv": password_version(user),
        },
        settings.jwt_secret_key.get_secret_value(),
        algorithm="HS256",
    )
