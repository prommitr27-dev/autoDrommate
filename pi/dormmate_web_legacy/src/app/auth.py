import hmac
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    hash_password,
    password_version,
    verify_password,
)
from app.db import get_db
from app.line_identity import LineIdentityVerifier, get_line_identity_verifier
from app.models import User, UserRole

router = APIRouter(prefix="/auth", tags=["authentication"])
bearer = HTTPBearer(auto_error=False)
DB = Annotated[Session, Depends(get_db)]
# Comparable password-hash work for unknown usernames.
_dummy_hash = hash_password("unused-dummy-password")


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: SecretStr = Field(min_length=1, max_length=1024)


class PasswordChangeRequest(BaseModel):
    current_password: SecretStr = Field(min_length=1, max_length=1024)
    new_password: SecretStr = Field(min_length=12, max_length=1024)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    must_change_password: bool


class LineTokenRequest(BaseModel):
    id_token: SecretStr = Field(min_length=1, max_length=10000)


def unauthorized() -> HTTPException:
    return HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"})


def get_current_user(
    db: DB,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> User:
    if credentials is None:
        raise unauthorized()
    try:
        payload = jwt.decode(
            credentials.credentials,
            get_settings().jwt_secret_key.get_secret_value(),
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "iat", "pwdv"]},
        )
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized() from None
    user = db.get(User, user_id)
    version = payload.get("pwdv")
    if (
        user is None
        or not user.is_active
        or not isinstance(version, str)
        or not hmac.compare_digest(version, password_version(user))
    ):
        raise unauthorized()
    return user


def require_password_changed(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Use on every future protected business endpoint."""
    if user.must_change_password:
        raise HTTPException(403, "Password change required")
    return user


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: DB):
    user = db.scalar(select(User).where(User.username == body.username))
    valid = verify_password(
        body.password.get_secret_value(), user.password_hash if user else _dummy_hash
    )
    if not valid or user is None or not user.is_active:
        raise unauthorized()
    return TokenResponse(
        access_token=create_access_token(user), must_change_password=user.must_change_password
    )


@router.post("/line")
def line_login(
    body: LineTokenRequest,
    db: DB,
    verifier: Annotated[LineIdentityVerifier, Depends(get_line_identity_verifier)],
):
    identity = verifier.verify_id_token(body.id_token.get_secret_value())
    user = db.scalar(select(User).where(User.line_user_id == identity.line_user_id))
    if user is None:
        return {"link_required": True}
    if user.role != UserRole.RESIDENT or not user.is_active:
        raise unauthorized()
    return TokenResponse(
        access_token=create_access_token(user), must_change_password=user.must_change_password
    )


@router.post("/change-password", response_model=TokenResponse)
def change_password(
    body: PasswordChangeRequest,
    db: DB,
    user: Annotated[User, Depends(get_current_user)],
):
    # Lock and refresh to serialize concurrent changes and check the latest hash.
    db.refresh(user, with_for_update=True)
    if not user.is_active or not verify_password(
        body.current_password.get_secret_value(), user.password_hash
    ):
        raise unauthorized()
    if verify_password(body.new_password.get_secret_value(), user.password_hash):
        raise HTTPException(400, "New password must differ from current password")
    user.password_hash = hash_password(body.new_password.get_secret_value())
    user.must_change_password = False
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user), must_change_password=False)


@router.get("/me")
def me(user: Annotated[User, Depends(require_password_changed)]):
    return {
        "id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "role": user.role,
    }
