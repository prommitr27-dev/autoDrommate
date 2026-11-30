from datetime import UTC, datetime
from decimal import Decimal
from io import BytesIO

import pytest
from PIL import Image
from sqlalchemy import inspect, select

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password
from app.main import app
from app.meters import get_meter_reader
from app.models import (
    AuditLog,
    Meter,
    MeterReading,
    MeterType,
    OcrSource,
    ReadingSource,
    RobotCapture,
    RobotCaptureStatus,
    Room,
    User,
    UserRole,
    VerificationStatus,
)
from app.ocr import OcrResult

pytestmark = pytest.mark.integration


class ServerCandidateReader:
    def read(self, image: bytes, meter_type: MeterType, metadata: dict[str, str]) -> OcrResult:
        assert image
        assert meter_type == MeterType.ELECTRICITY
        assert metadata["robot_capture_id"]
        return OcrResult(Decimal("77.125"), Decimal("0.9900"), None, None, "test-server")


def auth_header(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user)}"}


@pytest.fixture
def admin(db) -> User:
    user = User(
        username="robot-admin",
        full_name="Robot Admin",
        password_hash=hash_password("admin-secure-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def resident(db) -> User:
    user = User(
        username="robot-resident",
        full_name="Robot Resident",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


def image_bytes() -> bytes:
    output = BytesIO()
    Image.new("RGB", (20, 20), "white").save(output, format="JPEG")
    return output.getvalue()


def upload_capture(client, monkeypatch) -> int:
    monkeypatch.setenv("ROBOT_PI_TOKEN", "robot-test-token")
    get_settings.cache_clear()
    response = client.post(
        "/robot/device/pi/captures",
        headers={"X-Robot-Token": "robot-test-token"},
        data={"pi_ocr_value": "12.500", "pi_ocr_confidence": "0.8750"},
        files={"image": ("capture.jpg", image_bytes(), "image/jpeg")},
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_robot_server_ocr_migration_columns_are_available(migrated_engine):
    engine, _ = migrated_engine
    columns = {column["name"] for column in inspect(engine).get_columns("robot_captures")}
    reading_columns = {column["name"] for column in inspect(engine).get_columns("meter_readings")}
    assert "server_ocr_value" in columns
    assert "server_ocr_value" in reading_columns


def test_server_ocr_requires_admin(client, db, image_storage, monkeypatch, resident):
    capture_id = upload_capture(client, monkeypatch)
    assert client.post(f"/robot/captures/{capture_id}/server-ocr").status_code == 401
    assert (
        client.post(
            f"/robot/captures/{capture_id}/server-ocr", headers=auth_header(resident)
        ).status_code
        == 403
    )


def test_server_ocr_preserves_pi_candidate_and_stores_separate_candidate(
    client, db, image_storage, monkeypatch, admin
):
    capture_id = upload_capture(client, monkeypatch)
    app.dependency_overrides[get_meter_reader] = lambda: ServerCandidateReader()
    try:
        response = client.post(
            f"/robot/captures/{capture_id}/server-ocr", headers=auth_header(admin)
        )
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    assert response.status_code == 200, response.text
    assert response.json()["pi_ocr_value"] == "12.500"
    assert response.json()["pi_ocr_confidence"] == "0.8750"
    assert response.json()["server_ocr_value"] == "77.125"
    audit_event = db.scalar(
        select(AuditLog).where(AuditLog.action == "robot_capture_server_ocr_requested")
    )
    assert audit_event is not None
    assert audit_event.actor_admin_id == admin.id
    capture = db.get(RobotCapture, capture_id)
    assert capture is not None
    assert capture.status == RobotCaptureStatus.UNASSIGNED
    assert capture.pi_ocr_value == Decimal("12.500")
    assert capture.pi_ocr_confidence == Decimal("0.8750")
    assert capture.server_ocr_value == Decimal("77.125")


def test_submitted_capture_server_ocr_keeps_reading_unverified(
    client, db, image_storage, monkeypatch, admin
):
    room = Room(room_number="R-ROBOT", floor=1)
    db.add(room)
    db.flush()
    meter = Meter(room_id=room.id, type=MeterType.ELECTRICITY, is_active=True)
    db.add(meter)
    db.commit()
    capture_id = upload_capture(client, monkeypatch)
    submitted = client.post(
        f"/robot/captures/{capture_id}/submit",
        headers=auth_header(admin),
        json={"room_number": room.room_number, "meter_type": "electricity"},
    )
    assert submitted.status_code == 200, submitted.text
    reading_id = submitted.json()["reading_id"]
    submitted_audit = db.scalar(
        select(AuditLog).where(AuditLog.action == "robot_capture_submitted")
    )
    assert submitted_audit is not None
    assert submitted_audit.actor_admin_id == admin.id
    assert submitted_audit.room_id == room.id
    assert (
        client.post(
            f"/robot/captures/{capture_id}/submit",
            headers=auth_header(admin),
            json={"room_number": room.room_number, "meter_type": "electricity"},
        ).status_code
        == 409
    )
    assert (
        client.post(f"/robot/captures/{capture_id}/discard", headers=auth_header(admin)).status_code
        == 409
    )
    app.dependency_overrides[get_meter_reader] = lambda: ServerCandidateReader()
    try:
        response = client.post(
            f"/robot/captures/{capture_id}/server-ocr", headers=auth_header(admin)
        )
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    assert response.status_code == 200, response.text
    reading = db.get(MeterReading, reading_id)
    assert reading is not None
    assert reading.ocr_value == Decimal("12.500")
    assert reading.ocr_confidence == Decimal("0.8750")
    assert reading.server_ocr_value == Decimal("77.125")
    assert reading.verification_status == VerificationStatus.PENDING
    review = client.get(f"/admin/meter-readings/{reading_id}", headers=auth_header(admin))
    assert review.status_code == 200
    assert review.json()["source"] == "robot"
    assert review.json()["ocr_source"] == "pi"
    assert review.json()["ocr_value"] == "12.500"
    assert review.json()["pi_ocr_value"] == "12.500"
    assert review.json()["pi_ocr_confidence"] == "0.8750"
    assert review.json()["server_ocr_value"] == "77.125"
    assert review.json()["verification_status"] == "pending"
    assert review.json()["raw_image_url"]
    assert review.json()["verified_value"] is None
    approved = client.post(
        f"/admin/meter-readings/{reading_id}/verify",
        headers=auth_header(admin),
        json={"value": "12.500"},
    )
    assert approved.status_code == 200
    assert approved.json()["verification_status"] == "approved"
    assert approved.json()["verified_value"] == "12.500"


def test_discarded_capture_rejects_server_ocr(client, db, image_storage, monkeypatch, admin):
    capture_id = upload_capture(client, monkeypatch)
    assert (
        client.post(f"/robot/captures/{capture_id}/discard", headers=auth_header(admin)).status_code
        == 200
    )
    discarded_audit = db.scalar(
        select(AuditLog).where(AuditLog.action == "robot_capture_discarded")
    )
    assert discarded_audit is not None
    assert discarded_audit.actor_admin_id == admin.id
    assert (
        client.post(f"/robot/captures/{capture_id}/discard", headers=auth_header(admin)).status_code
        == 409
    )
    assert (
        client.post(
            f"/robot/captures/{capture_id}/submit",
            headers=auth_header(admin),
            json={"room_number": "unused", "meter_type": "electricity"},
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/robot/captures/{capture_id}/server-ocr", headers=auth_header(admin)
        ).status_code
        == 409
    )


def test_robot_capture_received_audit_uses_disabled_device_actor(
    client, db, image_storage, monkeypatch
):
    upload_capture(client, monkeypatch)
    event = db.scalar(select(AuditLog).where(AuditLog.action == "robot_capture_received"))
    assert event is not None
    actor = db.get(User, event.actor_admin_id)
    assert actor is not None
    assert actor.username == "__system_robot_device__"
    assert actor.is_active is False
    assert "token" not in AuditLog.__table__.columns
    assert "metadata" not in AuditLog.__table__.columns


def test_manual_reading_review_serialization_remains_compatible(client, db, image_storage, admin):
    room = Room(room_number="R-MANUAL", floor=1)
    db.add(room)
    db.flush()
    meter = Meter(room_id=room.id, type=MeterType.ELECTRICITY, is_active=True)
    db.add(meter)
    db.flush()
    reading = MeterReading(
        meter_id=meter.id,
        captured_at=datetime.now(UTC),
        source=ReadingSource.MANUAL,
        raw_image_key="manual-missing.jpg",
        raw_image_content_type="image/jpeg",
        ocr_value=Decimal("55.125"),
        ocr_confidence=Decimal("0.9100"),
        ocr_source=OcrSource.SERVER,
        verification_status=VerificationStatus.PENDING,
    )
    db.add(reading)
    db.commit()
    response = client.get(f"/admin/meter-readings/{reading.id}", headers=auth_header(admin))
    assert response.status_code == 200
    payload = response.json()
    assert payload["source"] == "manual"
    assert payload["ocr_source"] == "server"
    assert payload["ocr_value"] == "55.125"
    assert payload["pi_ocr_value"] is None
    assert payload["server_ocr_value"] is None
