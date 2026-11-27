from decimal import Decimal
from io import BytesIO

import pytest
from PIL import Image
from sqlalchemy import select

from app.core.security import create_access_token, hash_password
from app.main import app
from app.meters import get_meter_reader
from app.models import (
    AuditLog,
    Meter,
    MeterReading,
    Room,
    User,
    UserRole,
    VerificationStatus,
)
from app.ocr import OcrResult

pytestmark = pytest.mark.integration


def headers(user):
    return {"Authorization": f"Bearer {create_access_token(user)}"}


@pytest.fixture
def admin(db):
    user = User(
        username="meter-admin",
        full_name="Meter Admin",
        password_hash=hash_password("admin-secure-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def resident(db):
    user = User(
        username="meter-resident",
        full_name="Meter Resident",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def room(db):
    room = Room(room_number="305", floor=3)
    db.add(room)
    db.commit()
    return room


def image_bytes(image_format="JPEG"):
    stream = BytesIO()
    Image.new("RGB", (20, 20), color="white").save(stream, format=image_format)
    return stream.getvalue()


def create_meter(client, admin, room, meter_type="electricity"):
    return client.post(
        "/admin/meters",
        headers=headers(admin),
        json={"room_id": room.id, "type": meter_type, "serial_number": "SERIAL-1"},
    )


def upload(client, admin, meter_id, data, filename="meter.jpg", content_type="image/jpeg"):
    return client.post(
        f"/admin/meters/{meter_id}/readings",
        headers=headers(admin),
        files={"image": (filename, data, content_type)},
    )


def test_admin_creates_electricity_and_water_meters(client, admin, room):
    electricity = create_meter(client, admin, room)
    water = create_meter(client, admin, room, "water")
    assert electricity.status_code == 201
    assert electricity.json()["type"] == "electricity"
    assert electricity.json()["room"]["room_number"] == "305"
    assert water.status_code == 201
    assert water.json()["type"] == "water"


def test_resident_cannot_access_meter_admin_apis(client, resident):
    assert client.get("/admin/meters", headers=headers(resident)).status_code == 403
    assert client.get("/admin/meter-readings", headers=headers(resident)).status_code == 403


def test_meter_requires_existing_active_room_and_unique_active_type(client, db, admin, room):
    assert (
        client.post(
            "/admin/meters", headers=headers(admin), json={"room_id": 99999, "type": "electricity"}
        ).status_code
        == 404
    )
    assert create_meter(client, admin, room).status_code == 201
    assert create_meter(client, admin, room).status_code == 409
    room.is_active = False
    db.commit()
    assert (
        client.post(
            "/admin/meters", headers=headers(admin), json={"room_id": room.id, "type": "water"}
        ).status_code
        == 409
    )


def test_retired_meter_is_preserved_and_allows_replacement(client, db, admin, room):
    original = create_meter(client, admin, room).json()
    retired = client.patch(
        f"/admin/meters/{original['id']}", headers=headers(admin), json={"is_active": False}
    )
    assert retired.status_code == 200
    assert retired.json()["is_active"] is False
    assert retired.json()["retired_at"] is not None
    replacement = create_meter(client, admin, room).json()
    assert replacement["id"] != original["id"]
    assert db.get(Meter, original["id"]).is_active is False
    assert db.scalar(select(AuditLog).where(AuditLog.action == "meter_retired"))


@pytest.mark.parametrize(
    ("image_format", "filename", "content_type"),
    [("JPEG", "reading.jpg", "image/jpeg"), ("PNG", "reading.png", "image/png")],
)
def test_admin_uploads_valid_image_as_pending_manual_reading(
    client, db, image_storage, admin, room, image_format, filename, content_type
):
    meter = create_meter(client, admin, room).json()
    response = upload(client, admin, meter["id"], image_bytes(image_format), filename, content_type)
    assert response.status_code == 201
    reading = response.json()
    assert reading["source"] == "manual"
    assert reading["verification_status"] == "pending"
    assert (
        reading["ocr_value"] is None
        and reading["ocr_confidence"] is None
        and reading["verified_value"] is None
    )
    assert "raw_image_key" not in reading and "path" not in str(reading)
    assert reading["raw_image_available"] is True
    stored = db.get(MeterReading, reading["id"])
    assert image_storage.path_for(stored.raw_image_key)
    assert db.scalar(select(AuditLog).where(AuditLog.action == "meter_reading_uploaded"))


def test_upload_rejects_invalid_and_oversized_files(client, image_storage, admin, room):
    meter = create_meter(client, admin, room).json()
    assert upload(client, admin, meter["id"], b"not an image", "fake.jpg").status_code == 422
    assert upload(client, admin, meter["id"], b"x" * 1025, "large.jpg").status_code == 413
    assert image_storage.path_for("raw/does-not-exist.jpg") is None


def test_protected_image_delivery_and_verification(
    client, db, image_storage, admin, resident, room
):
    meter = create_meter(client, admin, room).json()
    payload = image_bytes()
    reading = upload(client, admin, meter["id"], payload).json()
    image = client.get(reading["raw_image_url"], headers=headers(admin))
    assert image.status_code == 200
    assert image.headers["content-type"].startswith("image/jpeg")
    assert image.content == payload
    assert client.get(reading["raw_image_url"], headers=headers(resident)).status_code == 403
    verified = client.post(
        f"/admin/meter-readings/{reading['id']}/verify",
        headers=headers(admin),
        json={"value": "4817.250"},
    )
    assert verified.status_code == 200
    result = verified.json()
    assert result["verification_status"] == "approved"
    assert result["verified_value"] == "4817.250"
    assert result["verified_at"] is not None
    stored = db.get(MeterReading, reading["id"])
    assert stored.verified_by == admin.id
    assert stored.verification_status == VerificationStatus.APPROVED
    assert db.scalar(select(AuditLog).where(AuditLog.action == "meter_reading_verified"))


def test_reading_history_filters_and_survives_retirement(client, db, image_storage, admin, room):
    meter = create_meter(client, admin, room).json()
    reading = upload(client, admin, meter["id"], image_bytes()).json()
    client.patch(f"/admin/meters/{meter['id']}", headers=headers(admin), json={"is_active": False})
    listed = client.get(
        f"/admin/meter-readings?room_id={room.id}&meter_type=electricity&verification_status=pending",
        headers=headers(admin),
    )
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    detail = client.get(f"/admin/meter-readings/{reading['id']}", headers=headers(admin))
    assert detail.status_code == 200
    assert db.get(MeterReading, reading["id"]).meter_id == meter["id"]


def test_upload_to_retired_meter_is_rejected(client, admin, room):
    meter = create_meter(client, admin, room).json()
    client.patch(f"/admin/meters/{meter['id']}", headers=headers(admin), json={"is_active": False})
    assert upload(client, admin, meter["id"], image_bytes()).status_code == 409


class SuccessfulReader:
    def read(self, image, meter_type, metadata):
        del image, meter_type, metadata
        return OcrResult(
            Decimal("4817.000"), Decimal("0.9300"), image_bytes("PNG"), "image/png", "stub"
        )


class FailingReader:
    def read(self, image, meter_type, metadata):
        del image, meter_type, metadata
        return OcrResult(None, None, None, None, "stub", "No unambiguous digits")


def test_admin_processes_ocr_saves_crop_and_preserves_raw(client, db, image_storage, admin, room):
    meter = create_meter(client, admin, room).json()
    raw = image_bytes()
    reading = upload(client, admin, meter["id"], raw).json()
    app.dependency_overrides[get_meter_reader] = lambda: SuccessfulReader()
    try:
        processed = client.post(
            f"/admin/meter-readings/{reading['id']}/process-ocr", headers=headers(admin)
        )
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    assert processed.status_code == 200
    result = processed.json()
    assert result["ocr_processing_status"] == "succeeded"
    assert result["ocr_value"] == "4817.000"
    assert result["ocr_confidence"] == "0.9300"
    assert result["cropped_image_url"]
    assert client.get(result["cropped_image_url"], headers=headers(admin)).status_code == 200
    stored = db.get(MeterReading, reading["id"])
    assert image_storage.read(stored.raw_image_key) == raw
    assert stored.cropped_image_key
    assert "raw_image_key" not in result and "cropped_image_key" not in result


def test_resident_cannot_process_ocr_and_failure_is_retry_safe(
    client, db, image_storage, admin, resident, room
):
    meter = create_meter(client, admin, room).json()
    reading = upload(client, admin, meter["id"], image_bytes()).json()
    assert (
        client.post(
            f"/admin/meter-readings/{reading['id']}/process-ocr", headers=headers(resident)
        ).status_code
        == 403
    )
    app.dependency_overrides[get_meter_reader] = lambda: FailingReader()
    try:
        failed = client.post(
            f"/admin/meter-readings/{reading['id']}/process-ocr", headers=headers(admin)
        )
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    assert failed.status_code == 200
    assert failed.json()["ocr_processing_status"] == "failed"
    assert failed.json()["ocr_error"] == "No unambiguous digits"
    assert db.get(MeterReading, reading["id"])
    app.dependency_overrides[get_meter_reader] = lambda: SuccessfulReader()
    try:
        retried = client.post(
            f"/admin/meter-readings/{reading['id']}/process-ocr", headers=headers(admin)
        )
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    assert retried.json()["ocr_processing_status"] == "succeeded"


def test_ocr_verification_uses_approved_or_corrected_and_never_overwrites_ocr(
    client, db, image_storage, admin, room
):
    meter = create_meter(client, admin, room).json()
    first = upload(client, admin, meter["id"], image_bytes()).json()
    second = upload(client, admin, meter["id"], image_bytes()).json()
    app.dependency_overrides[get_meter_reader] = lambda: SuccessfulReader()
    try:
        client.post(f"/admin/meter-readings/{first['id']}/process-ocr", headers=headers(admin))
        client.post(f"/admin/meter-readings/{second['id']}/process-ocr", headers=headers(admin))
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    approved = client.post(
        f"/admin/meter-readings/{first['id']}/verify",
        headers=headers(admin),
        json={"value": "4817"},
    )
    corrected = client.post(
        f"/admin/meter-readings/{second['id']}/verify",
        headers=headers(admin),
        json={"value": "4818"},
    )
    assert approved.json()["verification_status"] == "approved"
    assert corrected.json()["verification_status"] == "corrected"
    assert db.get(MeterReading, first["id"]).ocr_value == Decimal("4817.000")
    app.dependency_overrides[get_meter_reader] = lambda: FailingReader()
    try:
        client.post(f"/admin/meter-readings/{second['id']}/process-ocr", headers=headers(admin))
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    assert db.get(MeterReading, second["id"]).verified_value == Decimal("4818.000")


def test_ocr_stats_compare_verified_values(client, image_storage, admin, room):
    meter = create_meter(client, admin, room).json()
    for value in ("4817", "4818"):
        reading = upload(client, admin, meter["id"], image_bytes()).json()
        app.dependency_overrides[get_meter_reader] = lambda: SuccessfulReader()
        try:
            client.post(
                f"/admin/meter-readings/{reading['id']}/process-ocr", headers=headers(admin)
            )
        finally:
            app.dependency_overrides.pop(get_meter_reader, None)
        client.post(
            f"/admin/meter-readings/{reading['id']}/verify",
            headers=headers(admin),
            json={"value": value},
        )
    stats = client.get("/admin/meter-readings/ocr-stats", headers=headers(admin))
    assert stats.status_code == 200
    assert stats.json()["total_processed"] == 2
    assert stats.json()["exact_matches"] == 1
    assert stats.json()["corrections_required"] == 1
    assert stats.json()["accuracy_percentage"] == "50.00"
