import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.auth import get_line_identity_verifier
from app.core.security import create_access_token, hash_password
from app.line_identity import VerifiedLineIdentity
from app.models import AuditLog, User, UserRole

pytestmark = pytest.mark.integration


class StubVerifier:
    def __init__(self, identities=None, failure=None):
        self.identities = identities or {}
        self.failure = failure

    def verify_id_token(self, token):
        if self.failure:
            raise self.failure
        identity = self.identities.get(token)
        if identity is None:
            raise HTTPException(401, "LINE token verification failed")
        return VerifiedLineIdentity(identity)


def user(name, role=UserRole.RESIDENT, **kwargs):
    kwargs.setdefault("must_change_password", False)
    return User(
        username=name,
        full_name=name.title(),
        password_hash=hash_password("resident-secure-password"),
        role=role,
        **kwargs,
    )


def headers(account):
    return {"Authorization": f"Bearer {create_access_token(account)}"}


def test_line_login_linking_conflicts_and_safe_responses(client, db):
    linked, other, admin = (
        user("linked", line_user_id="U-linked"),
        user("other"),
        user("admin", UserRole.ADMIN, line_user_id="U-admin"),
    )
    db.add_all([linked, other, admin])
    db.commit()
    client.app.dependency_overrides[get_line_identity_verifier] = lambda: StubVerifier(
        {"good": "U-linked", "new": "U-new", "admin": "U-admin"}
    )
    try:
        login = client.post("/auth/line", json={"id_token": "good"})
        assert login.status_code == 200 and login.json()["access_token"]
        assert client.post("/auth/line", json={"id_token": "new"}).json() == {"link_required": True}
        assert client.post("/auth/line", json={"id_token": "admin"}).status_code == 401
        linked_result = client.post(
            "/resident/line/link", headers=headers(other), json={"id_token": "new"}
        )
        assert linked_result.status_code == 204
        conflict = client.post(
            "/resident/line/link", headers=headers(linked), json={"id_token": "new"}
        )
        assert (
            conflict.status_code == 409
            and "other" not in conflict.text
            and "U-new" not in conflict.text
        )
        assert "good" not in str(login.json())
        assert "good" not in str(db.scalars(select(AuditLog)).all())
        assert client.delete("/resident/line", headers=headers(other)).status_code == 204
        assert (
            client.post(
                "/auth/login", json={"username": "other", "password": "resident-secure-password"}
            ).status_code
            == 200
        )
    finally:
        client.app.dependency_overrides.pop(get_line_identity_verifier, None)


def test_line_verification_password_gate_inactive_and_admin_unlink(client, db):
    pending, inactive, admin = (
        user("pending", must_change_password=True),
        user("inactive", is_active=False, line_user_id="U-inactive"),
        user("admin", UserRole.ADMIN),
    )
    db.add_all([pending, inactive, admin])
    db.commit()
    client.app.dependency_overrides[get_line_identity_verifier] = lambda: StubVerifier(
        {"pending": "U-pending", "inactive": "U-inactive"}
    )
    try:
        assert (
            client.post(
                "/resident/line/link", headers=headers(pending), json={"id_token": "pending"}
            ).status_code
            == 403
        )
        assert client.post("/auth/line", json={"id_token": "inactive"}).status_code == 401
        pending.must_change_password = False
        pending.line_user_id = "U-pending"
        db.commit()
        assert (
            client.delete(f"/admin/residents/{pending.id}/line", headers=headers(admin)).status_code
            == 204
        )
        assert pending.line_user_id is None
    finally:
        client.app.dependency_overrides.pop(get_line_identity_verifier, None)


def test_line_invalid_and_missing_configuration_are_safe(client, db, monkeypatch):
    account = user("resident")
    db.add(account)
    db.commit()
    client.app.dependency_overrides[get_line_identity_verifier] = lambda: StubVerifier(
        failure=HTTPException(401, "LINE token verification failed")
    )
    try:
        assert client.post("/auth/line", json={"id_token": "expired"}).status_code == 401
        assert client.post("/auth/line", json={"line_user_id": "U-any"}).status_code == 422
    finally:
        client.app.dependency_overrides.pop(get_line_identity_verifier, None)
