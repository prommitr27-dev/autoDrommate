from datetime import UTC, datetime

import pytest
from sqlalchemy import select
from test_billing import headers, setup_room

from app.models import AuditLog, MaintenanceRequest, MaintenanceStatus, RoomAssignment

pytestmark = pytest.mark.integration


def create(client, resident, **data):
    return client.post(
        "/resident/maintenance",
        headers=headers(resident),
        data={
            "category": data.get("category", "plumbing"),
            "title": data.get("title", "Leaking tap"),
            "description": data.get("description", "Water drips from the tap."),
        },
        files=data.get("files"),
    )


def test_resident_request_uses_current_room_and_is_historically_owned(client, db):
    admin, first, room, _, _ = setup_room(db, "901")
    created = create(client, first)
    assert created.status_code == 201
    request_id = created.json()["id"]
    assert created.json()["room_number"] == room.room_number
    assignment = db.scalar(select(RoomAssignment).where(RoomAssignment.resident_id == first.id))
    assignment.move_out_at = datetime(2026, 9, 14, tzinfo=UTC)
    db.commit()

    assert client.get("/resident/maintenance", headers=headers(first)).json()[0]["id"] == request_id
    assert (
        client.get(f"/resident/maintenance/{request_id}", headers=headers(first)).status_code == 200
    )
    no_current_room = create(client, first, title="No room")
    assert no_current_room.status_code == 409
    assert client.get("/admin/maintenance", headers=headers(admin)).status_code == 200


def test_maintenance_is_private_and_admin_status_changes_are_audited(client, db):
    admin, first, room, _, _ = setup_room(db, "902")
    created = create(client, first, category="electrical")
    request_id = created.json()["id"]
    _, second, _, _, _ = setup_room(db, "903")
    assert (
        client.get(f"/resident/maintenance/{request_id}", headers=headers(second)).status_code
        == 404
    )
    assert (
        client.get(f"/resident/maintenance/{request_id}/image", headers=headers(second)).status_code
        == 404
    )
    assert (
        client.patch(
            f"/admin/maintenance/{request_id}",
            headers=headers(first),
            json={"status": "in_progress"},
        ).status_code
        == 403
    )
    progressing = client.patch(
        f"/admin/maintenance/{request_id}",
        headers=headers(admin),
        json={"status": "in_progress", "admin_note": "Technician scheduled"},
    )
    assert progressing.status_code == 200
    assert progressing.json()["status"] == "in_progress"
    resolved = client.patch(
        f"/admin/maintenance/{request_id}", headers=headers(admin), json={"status": "resolved"}
    )
    assert resolved.status_code == 200 and resolved.json()["resolved_at"] is not None
    assert (
        client.patch(
            f"/admin/maintenance/{request_id}", headers=headers(admin), json={"status": "open"}
        ).status_code
        == 409
    )
    assert (
        db.scalar(select(MaintenanceRequest).where(MaintenanceRequest.id == request_id)).status
        == MaintenanceStatus.RESOLVED
    )
    assert db.scalar(
        select(AuditLog).where(AuditLog.action == "maintenance_request_status_updated")
    )


def test_maintenance_image_is_protected_and_never_returns_storage_key(client, db, image_storage):
    _, resident, _, _, _ = setup_room(db, "904")
    png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\xcf\xc0\xf0\x1f\x00\x05\x00\x01\xff\x89\x99=\x1d\x00\x00\x00\x00IEND\xaeB`\x82"
    created = create(client, resident, files={"image": ("issue.png", png, "image/png")})
    assert created.status_code == 201
    body = created.json()
    assert "image_key" not in body and "storage" not in body
    image = client.get(body["image_url"], headers=headers(resident))
    assert image.status_code == 200 and image.headers["content-type"] == "image/png"
