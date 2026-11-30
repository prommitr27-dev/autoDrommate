from datetime import UTC, datetime
from decimal import Decimal
from io import BytesIO

import pytest
from PIL import Image

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password
from app.main import app
from app.meters import get_meter_reader
from app.models import (
    Meter,
    MeterReading,
    MeterType,
    OcrProcessingStatus,
    OcrSource,
    ReadingSource,
    Room,
    RoomAssignment,
    User,
    UserRole,
    VerificationStatus,
)
from app.ocr import OcrResult
from app.robot import ESP32_COMMANDS

pytestmark = pytest.mark.integration

START = datetime(2026, 1, 1, tzinfo=UTC)
END = datetime(2026, 1, 31, 23, 59, tzinfo=UTC)


class FixedServerReader:
    def read(self, image: bytes, meter_type: MeterType, metadata: dict[str, str]) -> OcrResult:
        assert image and metadata["robot_capture_id"]
        return OcrResult(Decimal("126.650"), Decimal("0.9000"), None, None, "test-server")


def headers(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def jpg() -> bytes:
    output = BytesIO()
    Image.new("RGB", (24, 24), "white").save(output, format="JPEG")
    return output.getvalue()


@pytest.fixture
def admin(db) -> User:
    user = User(
        username="robot-e2e-admin",
        full_name="Robot E2E Admin",
        password_hash=hash_password("admin-secure-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    db.add(user)
    db.commit()
    return user


def configure_device_tokens(monkeypatch) -> None:
    monkeypatch.setenv("ROBOT_PI_TOKEN", "pi-test-token")
    monkeypatch.setenv("ROBOT_ESP32_TOKEN", "esp32-test-token")
    get_settings.cache_clear()


def upload(client, monkeypatch, value: str = "126.700") -> int:
    configure_device_tokens(monkeypatch)
    response = client.post(
        "/robot/device/pi/captures",
        headers={"X-Robot-Token": "pi-test-token"},
        data={
            "pi_ocr_value": value,
            "pi_ocr_confidence": "0.9100",
            "captured_at": "2026-01-15T10:00:00+00:00",
        },
        files={"image": ("pi-camera.jpg", jpg(), "image/jpeg")},
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def verified_reading(db, meter: Meter, captured_at: datetime, value: str) -> None:
    db.add(
        MeterReading(
            meter_id=meter.id,
            captured_at=captured_at,
            source=ReadingSource.MANUAL,
            raw_image_key=f"test/{meter.id}-{captured_at.isoformat()}.jpg",
            raw_image_content_type="image/jpeg",
            ocr_value=Decimal(value),
            ocr_confidence=Decimal("0.9900"),
            ocr_source=OcrSource.SERVER,
            ocr_processing_status=OcrProcessingStatus.SUCCEEDED,
            verified_value=Decimal(value),
            verification_status=VerificationStatus.APPROVED,
        )
    )


def test_robot_electricity_path_preserves_candidates_until_existing_verification(
    client, db, image_storage, monkeypatch, admin
):
    resident = User(
        username="robot-e2e-resident",
        full_name="Robot E2E Resident",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    room = Room(room_number="201", floor=2, monthly_rent=Decimal("2500.00"))
    db.add_all([resident, room])
    db.flush()
    db.add(RoomAssignment(room_id=room.id, resident_id=resident.id, move_in_at=START))
    electricity = Meter(room_id=room.id, type=MeterType.ELECTRICITY, is_active=True)
    water = Meter(room_id=room.id, type=MeterType.WATER, is_active=True)
    db.add_all([electricity, water])
    db.flush()
    verified_reading(db, electricity, datetime(2025, 12, 31, tzinfo=UTC), "100.000")
    verified_reading(db, water, datetime(2025, 12, 31, tzinfo=UTC), "10.000")
    verified_reading(db, water, datetime(2026, 1, 15, tzinfo=UTC), "12.000")
    db.commit()

    capture_id = upload(client, monkeypatch)
    submitted = client.post(
        f"/robot/captures/{capture_id}/submit",
        headers=headers(admin),
        json={"room_number": "201", "meter_type": "electricity"},
    )
    assert submitted.status_code == 200, submitted.text
    reading_id = submitted.json()["reading_id"]
    reading = db.get(MeterReading, reading_id)
    assert reading is not None
    assert reading.meter_id == electricity.id
    assert reading.source == ReadingSource.ROBOT
    assert reading.ocr_source == OcrSource.PI
    assert reading.ocr_value == Decimal("126.700")
    assert reading.ocr_confidence == Decimal("0.9100")
    assert reading.verification_status == VerificationStatus.PENDING
    assert reading.verified_value is None

    review = client.get(f"/admin/meter-readings/{reading_id}", headers=headers(admin))
    assert review.status_code == 200
    assert review.json()["source"] == "robot"
    assert review.json()["ocr_source"] == "pi"
    assert review.json()["pi_ocr_value"] == "126.700"
    assert review.json()["pi_ocr_confidence"] == "0.9100"
    assert review.json()["server_ocr_value"] is None
    assert review.json()["raw_image_available"] is True
    assert review.json()["raw_image_url"]

    rate = client.post(
        "/admin/billing-rates",
        headers=headers(admin),
        json={
            "electricity_rate": "5.0000",
            "water_rate": "7.0000",
            "fixed_fees": "0.00",
            "effective_from": START.isoformat(),
        },
    )
    assert rate.status_code == 201, rate.text
    cycle = client.post(
        "/admin/billing-cycles",
        headers=headers(admin),
        json={
            "year": 2026,
            "month": 1,
            "period_start": START.isoformat(),
            "period_end": END.isoformat(),
        },
    )
    assert cycle.status_code == 201, cycle.text
    before_verification = client.post(
        f"/admin/billing-cycles/{cycle.json()['id']}/generate", headers=headers(admin)
    )
    assert before_verification.status_code == 200
    assert "missing_electricity_current_reading" in {
        issue["code"] for issue in before_verification.json()["bills"][0]["issues"]
    }

    app.dependency_overrides[get_meter_reader] = lambda: FixedServerReader()
    try:
        server_ocr = client.post(f"/robot/captures/{capture_id}/server-ocr", headers=headers(admin))
    finally:
        app.dependency_overrides.pop(get_meter_reader, None)
    assert server_ocr.status_code == 200
    assert server_ocr.json()["pi_ocr_value"] == "126.700"
    assert server_ocr.json()["pi_ocr_confidence"] == "0.9100"
    assert server_ocr.json()["server_ocr_value"] == "126.650"
    db.refresh(reading)
    assert reading.ocr_value == Decimal("126.700")
    assert reading.server_ocr_value == Decimal("126.650")
    assert reading.verification_status == VerificationStatus.PENDING

    approved = client.post(
        f"/admin/meter-readings/{reading_id}/verify",
        headers=headers(admin),
        json={"value": "126.700"},
    )
    assert approved.status_code == 200
    assert approved.json()["verification_status"] == "approved"
    assert approved.json()["verified_value"] == "126.700"
    after_verification = client.post(
        f"/admin/billing-cycles/{cycle.json()['id']}/generate", headers=headers(admin)
    )
    assert after_verification.status_code == 200
    bill = after_verification.json()["bills"][0]
    assert bill["electricity"]["usage"] == "26.700"
    assert bill["electricity"]["current"] == "126.700"


def test_robot_water_assignment_uses_active_water_meter(
    client, db, image_storage, monkeypatch, admin
):
    room = Room(room_number="201", floor=2)
    db.add(room)
    db.flush()
    electricity = Meter(room_id=room.id, type=MeterType.ELECTRICITY, is_active=True)
    water = Meter(room_id=room.id, type=MeterType.WATER, is_active=True)
    db.add_all([electricity, water])
    db.commit()
    capture_id = upload(client, monkeypatch, "45.600")
    submitted = client.post(
        f"/robot/captures/{capture_id}/submit",
        headers=headers(admin),
        json={"room_number": "201", "meter_type": "water"},
    )
    assert submitted.status_code == 200, submitted.text
    reading = db.get(MeterReading, submitted.json()["reading_id"])
    assert reading is not None
    assert reading.meter_id == water.id
    assert reading.meter_id != electricity.id
    assert reading.source == ReadingSource.ROBOT


def test_robot_capture_failure_cases_and_device_token_separation(
    client, db, image_storage, monkeypatch, admin
):
    configure_device_tokens(monkeypatch)
    invalid = client.post(
        "/robot/device/pi/captures",
        headers={"X-Robot-Token": "wrong"},
        files={"image": ("pi-camera.jpg", jpg(), "image/jpeg")},
    )
    assert invalid.status_code == 401
    esp32_token = client.post(
        "/robot/device/pi/captures",
        headers={"X-Robot-Token": "esp32-test-token"},
        files={"image": ("pi-camera.jpg", jpg(), "image/jpeg")},
    )
    assert esp32_token.status_code == 401

    resident = User(
        username="robot-e2e-nonadmin",
        full_name="Robot E2E Non-admin",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    db.add(resident)
    db.commit()
    unknown_capture = upload(client, monkeypatch)
    assert client.get("/robot/captures", headers=headers(resident)).status_code == 403
    assert (
        client.get(f"/robot/captures/{unknown_capture}", headers=headers(resident)).status_code
        == 403
    )
    assert (
        client.post(
            f"/robot/captures/{unknown_capture}/submit",
            headers=headers(admin),
            json={"room_number": "unknown", "meter_type": "electricity"},
        ).status_code
        == 404
    )

    retired_room = Room(room_number="202", floor=2)
    db.add(retired_room)
    db.flush()
    db.add(
        Meter(
            room_id=retired_room.id,
            type=MeterType.ELECTRICITY,
            is_active=False,
            retired_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
    )
    db.commit()
    retired_capture = upload(client, monkeypatch)
    assert (
        client.post(
            f"/robot/captures/{retired_capture}/submit",
            headers=headers(admin),
            json={"room_number": "202", "meter_type": "electricity"},
        ).status_code
        == 409
    )
    # PostgreSQL's active-room/type unique index prevents an ambiguous active pair.
    db.add(Meter(room_id=retired_room.id, type=MeterType.WATER, is_active=True))
    db.commit()
    with pytest.raises(Exception):
        db.add(Meter(room_id=retired_room.id, type=MeterType.WATER, is_active=True))
        db.commit()
    db.rollback()


def test_robot_relay_forwards_allowlist_with_dead_man_timeout(client, db, monkeypatch, admin):
    configure_device_tokens(monkeypatch)
    with client.websocket_connect("/robot/device/esp32?token=esp32-test-token") as esp32:
        status = client.get("/robot/status", headers=headers(admin))
        assert status.status_code == 200
        assert status.json()["esp32"]["connected"] is True
        assert status.json()["pi"]["connected"] is False
        for command in ESP32_COMMANDS:
            response = client.post(
                "/robot/esp32/command", headers=headers(admin), json={"command": command}
            )
            assert response.status_code == 200
            assert esp32.receive_json() == {
                "type": "command",
                "command": command,
                "timeout_ms": 750,
            }
        assert (
            client.post(
                "/robot/esp32/command", headers=headers(admin), json={"command": "DANCE"}
            ).status_code
            == 422
        )
    with client.websocket_connect("/robot/device/pi?token=pi-test-token"):
        status = client.get("/robot/status", headers=headers(admin))
        assert status.json()["pi"]["connected"] is True
