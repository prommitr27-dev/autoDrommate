from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import get_settings
from app.core.security import hash_password, verify_password
from app.models import User, UserRole

pytestmark = pytest.mark.integration


@pytest.fixture
def user(db):
    user = User(
        username="resident",
        full_name="Test Resident",
        role=UserRole.RESIDENT,
        password_hash=hash_password("temporary-password"),
    )
    db.add(user)
    db.commit()
    return user


def login(client, password="temporary-password"):
    return client.post("/auth/login", json={"username": "resident", "password": password})


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_temporary_password_flow(client, db, user):
    response = login(client)
    assert response.status_code == 200
    assert response.json()["must_change_password"] is True
    old_token = response.json()["access_token"]
    assert client.get("/auth/me", headers=headers(old_token)).status_code == 403
    changed = client.post(
        "/auth/change-password",
        headers=headers(old_token),
        json={
            "current_password": "temporary-password",
            "new_password": "new-secure-password",
        },
    )
    assert changed.status_code == 200
    assert changed.json()["must_change_password"] is False
    assert verify_password("new-secure-password", user.password_hash)
    assert client.get("/auth/me", headers=headers(old_token)).status_code == 401
    me = client.get("/auth/me", headers=headers(changed.json()["access_token"]))
    assert me.status_code == 200
    assert "password_hash" not in me.json()
    assert login(client).status_code == 401
    assert login(client, "new-secure-password").status_code == 200


def test_invalid_and_inactive_login(client, db, user):
    assert login(client, "wrong").status_code == 401
    assert (
        client.post("/auth/login", json={"username": "missing", "password": "wrong"}).status_code
        == 401
    )
    token = login(client).json()["access_token"]
    user.is_active = False
    db.commit()
    assert login(client).status_code == 401
    assert client.get("/auth/me", headers=headers(token)).status_code == 401


def test_password_reset_revokes_existing_token(client, db, user):
    user.must_change_password = False
    db.commit()
    token = login(client).json()["access_token"]
    assert client.get("/auth/me", headers=headers(token)).status_code == 200
    # Simulate a future administrator reset operation.
    user.password_hash = hash_password("new-temporary-password")
    user.must_change_password = True
    db.commit()
    assert client.get("/auth/me", headers=headers(token)).status_code == 401
    temporary_token = login(client, "new-temporary-password").json()["access_token"]
    assert client.get("/auth/me", headers=headers(temporary_token)).status_code == 403


@pytest.mark.parametrize("kind", ["expired", "tampered", "malformed"])
def test_invalid_tokens(client, user, kind):
    token = login(client).json()["access_token"]
    secret = get_settings().jwt_secret_key.get_secret_value()
    if kind == "expired":
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        payload["exp"] = datetime.now(UTC) - timedelta(minutes=1)
        token = jwt.encode(payload, secret, algorithm="HS256")
    elif kind == "tampered":
        token += "invalid"
    else:
        token = "not-a-token"
    assert client.get("/auth/me", headers=headers(token)).status_code == 401


@pytest.mark.parametrize(
    "current,new,status",
    [
        ("wrong", "new-secure-password", 401),
        ("temporary-password", "temporary-password", 400),
        ("temporary-password", "short", 422),
    ],
)
def test_reject_invalid_password_change(client, user, current, new, status):
    token = login(client).json()["access_token"]
    response = client.post(
        "/auth/change-password",
        headers=headers(token),
        json={
            "current_password": current,
            "new_password": new,
        },
    )
    assert response.status_code == status
