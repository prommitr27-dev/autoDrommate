from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.core.security import create_access_token, hash_password
from app.models import AuditLog, RoomAssignment, User, UserRole

pytestmark = pytest.mark.integration


def headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin(db):
    user = User(
        username="admin",
        full_name="Test Admin",
        password_hash=hash_password("admin-secure-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def admin_headers(admin):
    return headers(create_access_token(admin))


@pytest.fixture
def resident(db):
    user = User(
        username="existing-resident",
        full_name="Existing Resident",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


def create_resident(client, admin_headers, username="new-resident", password="temporary-password"):
    return client.post(
        "/admin/residents",
        headers=admin_headers,
        json={"username": username, "full_name": "New Resident", "temporary_password": password},
    )


def create_room(client, admin_headers, room_number="101", **extra):
    return client.post(
        "/admin/rooms",
        headers=admin_headers,
        json={"room_number": room_number, **extra},
    )


def test_admin_creates_resident_with_temporary_password_and_audit(client, db, admin, admin_headers):
    response = create_resident(client, admin_headers)
    assert response.status_code == 201
    result = response.json()
    assert result["username"] == "new-resident"
    assert result["is_active"] is True
    assert result["must_change_password"] is True
    assert "password_hash" not in result
    resident = db.get(User, result["id"])
    assert resident.role == UserRole.RESIDENT
    assert resident.password_hash != "temporary-password"
    audit = db.scalar(select(AuditLog).where(AuditLog.resident_id == resident.id))
    assert (audit.actor_admin_id, audit.action) == (admin.id, "resident_created")


def test_admin_resident_listing_pagination_and_details(client, admin_headers):
    created = create_resident(client, admin_headers).json()
    listed = client.get("/admin/residents?page=1&page_size=1", headers=admin_headers)
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert listed.json()["items"][0]["id"] == created["id"]
    detail = client.get(f"/admin/residents/{created['id']}", headers=admin_headers)
    assert detail.status_code == 200
    assert detail.json()["assignment_history"] == []
    assert "password_hash" not in detail.text


def test_resident_cannot_access_administration_or_other_resident_data(
    client, admin_headers, resident
):
    other = create_resident(client, admin_headers).json()
    resident_headers = headers(create_access_token(resident))
    assert client.get("/admin/residents", headers=resident_headers).status_code == 403
    assert (
        client.get(f"/admin/residents/{other['id']}", headers=resident_headers).status_code == 403
    )


def test_unauthenticated_cannot_access_administration(client):
    assert client.get("/admin/rooms").status_code == 401


def test_duplicate_username_is_rejected(client, admin_headers):
    assert create_resident(client, admin_headers).status_code == 201
    response = create_resident(client, admin_headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "Username already exists"


def test_reset_invalidates_existing_token(client, db, admin_headers, resident):
    old_token = create_access_token(resident)
    assert client.get("/auth/me", headers=headers(old_token)).status_code == 200
    response = client.post(
        f"/admin/residents/{resident.id}/reset-password",
        headers=admin_headers,
        json={"temporary_password": "new-temporary-password"},
    )
    assert response.status_code == 204
    assert client.get("/auth/me", headers=headers(old_token)).status_code == 401
    logged_in = client.post(
        "/auth/login", json={"username": resident.username, "password": "new-temporary-password"}
    )
    assert logged_in.status_code == 200
    assert logged_in.json()["must_change_password"] is True
    assert db.scalar(select(AuditLog).where(AuditLog.action == "resident_password_reset"))


def test_room_management_and_occupancy(client, db, admin_headers):
    first = create_resident(client, admin_headers, "first").json()
    second = create_resident(client, admin_headers, "second").json()
    room = create_room(client, admin_headers, floor=2).json()
    assert room == {
        "id": room["id"],
        "room_number": "101",
        "floor": 2,
        "is_active": True,
        "monthly_rent": "0.00",
    }
    assignment = client.post(
        f"/admin/residents/{first['id']}/move-in",
        headers=admin_headers,
        json={"room_id": room["id"]},
    )
    assert assignment.status_code == 201
    assert (
        client.post(
            f"/admin/residents/{second['id']}/move-in",
            headers=admin_headers,
            json={"room_id": room["id"]},
        ).status_code
        == 409
    )
    second_room = create_room(client, admin_headers, "102").json()
    assert (
        client.post(
            f"/admin/residents/{first['id']}/move-in",
            headers=admin_headers,
            json={"room_id": second_room["id"]},
        ).status_code
        == 409
    )
    rooms = client.get("/admin/rooms", headers=admin_headers).json()
    occupied = next(item for item in rooms if item["id"] == room["id"])
    assert occupied["occupancy_status"] == "occupied"
    assert occupied["current_resident"]["id"] == first["id"]
    assert db.scalar(select(AuditLog).where(AuditLog.action == "resident_moved_in"))


def test_move_out_preserves_history_and_room_can_be_reused(client, db, admin_headers):
    first = create_resident(client, admin_headers, "first").json()
    second = create_resident(client, admin_headers, "second").json()
    room = create_room(client, admin_headers).json()
    move_in = client.post(
        f"/admin/residents/{first['id']}/move-in",
        headers=admin_headers,
        json={"room_id": room["id"]},
    ).json()
    moved_out = client.post(
        f"/admin/residents/{first['id']}/move-out", headers=admin_headers, json={}
    )
    assert moved_out.status_code == 200
    assert moved_out.json()["id"] == move_in["id"]
    assert moved_out.json()["move_out_at"] is not None
    assert (
        client.post(
            f"/admin/residents/{second['id']}/move-in",
            headers=admin_headers,
            json={"room_id": room["id"]},
        ).status_code
        == 201
    )
    history = client.get(f"/admin/residents/{first['id']}", headers=admin_headers).json()
    assert history["current_room"] is None
    assert len(history["assignment_history"]) == 1
    assert history["assignment_history"][0]["move_out_at"] is not None
    assert db.scalar(select(RoomAssignment).where(RoomAssignment.id == move_in["id"]))
    assert db.scalar(select(AuditLog).where(AuditLog.action == "resident_moved_out"))


def test_move_in_rejects_inactive_resident_or_room(client, admin_headers):
    resident = create_resident(client, admin_headers).json()
    room = create_room(client, admin_headers).json()
    assert (
        client.post(
            f"/admin/residents/{resident['id']}/deactivate", headers=admin_headers
        ).status_code
        == 204
    )
    assert (
        client.post(
            f"/admin/residents/{resident['id']}/move-in",
            headers=admin_headers,
            json={"room_id": room["id"]},
        ).status_code
        == 409
    )
    active_resident = create_resident(client, admin_headers, "active").json()
    assert (
        client.patch(
            f"/admin/rooms/{room['id']}", headers=admin_headers, json={"is_active": False}
        ).status_code
        == 200
    )
    assert (
        client.post(
            f"/admin/residents/{active_resident['id']}/move-in",
            headers=admin_headers,
            json={"room_id": room["id"]},
        ).status_code
        == 409
    )


def test_deactivation_requires_explicit_move_out(client, admin_headers):
    resident = create_resident(client, admin_headers).json()
    room = create_room(client, admin_headers).json()
    client.post(
        f"/admin/residents/{resident['id']}/move-in",
        headers=admin_headers,
        json={"room_id": room["id"]},
    )
    assert (
        client.post(
            f"/admin/residents/{resident['id']}/deactivate", headers=admin_headers
        ).status_code
        == 409
    )
    client.post(f"/admin/residents/{resident['id']}/move-out", headers=admin_headers, json={})
    assert (
        client.post(
            f"/admin/residents/{resident['id']}/deactivate", headers=admin_headers
        ).status_code
        == 204
    )


def test_move_out_rejects_invalid_timestamp(client, admin_headers):
    first = create_resident(client, admin_headers, "first").json()
    room = create_room(client, admin_headers).json()
    start = datetime.now(UTC)
    client.post(
        f"/admin/residents/{first['id']}/move-in",
        headers=admin_headers,
        json={"room_id": room["id"], "move_in_at": start.isoformat()},
    )
    assert (
        client.post(
            f"/admin/residents/{first['id']}/move-out",
            headers=admin_headers,
            json={"move_out_at": (start - timedelta(seconds=1)).isoformat()},
        ).status_code
        == 422
    )


def test_safe_profile_and_room_updates(client, admin_headers):
    resident = create_resident(client, admin_headers).json()
    room = create_room(client, admin_headers).json()
    assert (
        client.patch(
            f"/admin/residents/{resident['id']}",
            headers=admin_headers,
            json={"full_name": "Renamed"},
        ).json()["full_name"]
        == "Renamed"
    )
    updated = client.patch(
        f"/admin/rooms/{room['id']}",
        headers=admin_headers,
        json={"room_number": "A-101", "floor": 3},
    )
    assert updated.status_code == 200
    assert updated.json()["room_number"] == "A-101"
