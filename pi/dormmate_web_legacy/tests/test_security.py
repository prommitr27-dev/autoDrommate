import jwt
import pytest
from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User, UserRole


def test_password_hashing():
    password = "example-long-password"
    hashed = hash_password(password)
    assert hashed.startswith("$argon2id$")
    assert password not in hashed
    assert hash_password(password) != hashed
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)
    assert not verify_password(password, "invalid hash")


def test_token_has_expiration_and_no_password():
    user = User(
        id=1,
        username="test",
        full_name="Test",
        role=UserRole.RESIDENT,
        password_hash=hash_password("example-long-password"),
    )
    token = create_access_token(user)
    payload = jwt.decode(
        token, get_settings().jwt_secret_key.get_secret_value(), algorithms=["HS256"]
    )
    assert payload["sub"] == "1"
    assert payload["exp"] > payload["iat"]
    assert "password_hash" not in payload
    assert "password" not in payload


@pytest.mark.parametrize(
    "secret", ["short", "replace-with-a-random-secret-of-at-least-32-characters"]
)
def test_reject_unsafe_jwt_secret(secret):
    with pytest.raises(ValidationError):
        Settings(jwt_secret_key=secret)
