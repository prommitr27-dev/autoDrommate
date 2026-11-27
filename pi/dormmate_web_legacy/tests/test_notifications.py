from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password
from app.line_messaging import LineMessagingClient
from app.models import (
    AuditLog,
    Meter,
    MeterReading,
    MeterType,
    NotificationDelivery,
    NotificationStatus,
    OcrProcessingStatus,
    ReadingSource,
    Room,
    RoomAssignment,
    User,
    UserRole,
    VerificationStatus,
)
from app.notification_service import dispatch

pytestmark = pytest.mark.integration

START = datetime(2026, 1, 1, tzinfo=UTC)
END = datetime(2026, 1, 31, 23, 59, tzinfo=UTC)


@pytest.fixture(autouse=True)
def configured_mini_app_permanent_url(monkeypatch):
    monkeypatch.setenv("LINE_MINI_APP_LIFF_URL", "https://miniapp.line.me/test-liff-id")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


class StubMessagingClient:
    def __init__(self, succeeds: bool):
        self.succeeds = succeeds
        self.calls: list[tuple[str, dict]] = []

    def send_bill_ready(self, line_user_id: str, payload: dict):
        self.calls.append((line_user_id, payload))
        if self.succeeds:
            return True, None, None
        return False, "network_error", "LINE delivery network failure"


def headers(user: User):
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def setup_finalizable_cycle(client, db, line_user_id: str | None = "U-linked"):
    admin = User(
        username="notification-admin",
        full_name="Notification Admin",
        password_hash=hash_password("admin-secure-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    resident = User(
        username="notification-resident",
        full_name="Notification Resident",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
        line_user_id=line_user_id,
    )
    room = Room(room_number="701", floor=7, monthly_rent=Decimal("1000.00"))
    db.add_all([admin, resident, room])
    db.flush()
    db.add(RoomAssignment(room_id=room.id, resident_id=resident.id, move_in_at=START))
    electricity = Meter(room_id=room.id, type=MeterType.ELECTRICITY)
    water = Meter(room_id=room.id, type=MeterType.WATER)
    db.add_all([electricity, water])
    db.flush()
    for meter, previous, current in (
        (electricity, "100.000", "120.000"),
        (water, "40.000", "50.000"),
    ):
        for captured_at, verified_value in (
            (datetime(2025, 12, 31, tzinfo=UTC), previous),
            (END, current),
        ):
            db.add(
                MeterReading(
                    meter_id=meter.id,
                    captured_at=captured_at,
                    source=ReadingSource.MANUAL,
                    raw_image_key=f"test/{meter.id}-{captured_at.isoformat()}.jpg",
                    raw_image_content_type="image/jpeg",
                    ocr_processing_status=OcrProcessingStatus.SUCCEEDED,
                    verified_value=Decimal(verified_value),
                    verification_status=VerificationStatus.APPROVED,
                )
            )
    db.commit()
    rate = client.post(
        "/admin/billing-rates",
        headers=headers(admin),
        json={
            "electricity_rate": "5.0000",
            "water_rate": "7.0000",
            "fixed_fees": "30.00",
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
    cycle_id = cycle.json()["id"]
    generated = client.post(f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin))
    assert generated.status_code == 200, generated.text
    return admin, resident, room, cycle_id


def test_finalization_sends_linked_resident_bill_notification(client, db, monkeypatch):
    admin, resident, _, cycle_id = setup_finalizable_cycle(client, db)
    messaging = StubMessagingClient(succeeds=True)
    monkeypatch.setattr("app.billing.get_line_messaging_client", lambda: messaging)

    finalized = client.post(f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin))

    assert finalized.status_code == 200, finalized.text
    delivery = db.scalar(select(NotificationDelivery))
    assert delivery.status == NotificationStatus.SENT
    assert delivery.sent_at is not None
    assert delivery.resident_id == resident.id
    assert messaging.calls[0][0] == "U-linked"
    payload = messaging.calls[0][1]
    assert payload["altText"] == "Your January 2026 dormitory bill is ready. Total ฿1,200.00."
    assert [item["text"] for item in payload["contents"]["body"]["contents"]][3:] == [
        "Electricity 20.000 units · ฿100.00",
        "Water 10.000 units · ฿70.00",
        "Room rent ฿1,000.00",
        "Fixed fees ฿30.00",
        "Total ฿1,200.00",
    ]
    bill_url = payload["contents"]["footer"]["contents"][0]["action"]["uri"]
    assert bill_url == f"https://miniapp.line.me/test-liff-id/resident/bills/{delivery.bill_id}"
    assert bill_url.startswith("https://miniapp.line.me/")
    listed = client.get(f"/admin/notifications?billing_cycle_id={cycle_id}", headers=headers(admin))
    assert listed.status_code == 200
    assert listed.json()[0]["status"] == "sent"
    assert "failure_code" not in listed.json()[0]
    assert "line_user_id" not in listed.json()[0]
    original_sent_at = delivery.sent_at
    resent = client.post(f"/admin/notifications/{delivery.id}/resend", headers=headers(admin))
    assert resent.status_code == 200, resent.text
    assert resent.json()["status"] == "sent"
    assert resent.json()["attempt_count"] == 2
    assert resent.json()["resend_count"] == 1
    assert delivery.sent_at == original_sent_at
    assert len(messaging.calls) == 2
    resent_url = messaging.calls[-1][1]["contents"]["footer"]["contents"][0]["action"]["uri"]
    assert resent_url == f"https://miniapp.line.me/test-liff-id/resident/bills/{delivery.bill_id}"
    assert db.scalar(select(AuditLog).where(AuditLog.action == "bill_notification_resent"))
    dispatch(db, delivery, messaging)
    assert len(messaging.calls) == 2
    assert db.scalars(select(NotificationDelivery)).all() == [delivery]


def test_unlinked_resident_is_safely_skipped_after_finalization(client, db, monkeypatch):
    admin, resident, _, cycle_id = setup_finalizable_cycle(client, db, line_user_id=None)
    messaging = StubMessagingClient(succeeds=True)
    monkeypatch.setattr("app.billing.get_line_messaging_client", lambda: messaging)

    finalized = client.post(f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin))

    assert finalized.status_code == 200
    assert finalized.json()["status"] == "finalized"
    delivery = db.scalar(select(NotificationDelivery))
    assert delivery.status == NotificationStatus.SKIPPED
    assert delivery.safe_failure_message == "Resident has not connected LINE."
    assert messaging.calls == []
    resident.line_user_id = "U-linked-later"
    db.commit()
    retried = client.post(f"/admin/notifications/{delivery.id}/retry", headers=headers(admin))
    assert retried.status_code == 200
    assert retried.json()["status"] == "sent"
    assert messaging.calls[0][0] == "U-linked-later"


def test_failed_delivery_is_retryable_without_refinalizing_cycle(client, db, monkeypatch):
    admin, resident, room, cycle_id = setup_finalizable_cycle(client, db)
    messaging = StubMessagingClient(succeeds=False)
    monkeypatch.setattr("app.billing.get_line_messaging_client", lambda: messaging)
    assert (
        client.post(
            f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin)
        ).status_code
        == 200
    )
    delivery = db.scalar(select(NotificationDelivery))
    assert delivery.status == NotificationStatus.FAILED
    assert delivery.failure_code == "network_error"

    resident.line_user_id = "U-historical"
    resident_assignment = db.scalar(
        select(RoomAssignment).where(RoomAssignment.resident_id == resident.id)
    )
    resident_assignment.move_out_at = datetime(2026, 2, 1, tzinfo=UTC)
    successor = User(
        username="notification-successor",
        full_name="Current Room Occupant",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
        line_user_id="U-successor",
    )
    db.add(successor)
    db.flush()
    db.add(
        RoomAssignment(
            room_id=room.id,
            resident_id=successor.id,
            move_in_at=datetime(2026, 2, 1, tzinfo=UTC),
        )
    )
    db.commit()

    messaging.succeeds = True
    retried = client.post(f"/admin/notifications/{delivery.id}/retry", headers=headers(admin))
    assert retried.status_code == 200, retried.text
    assert retried.json()["status"] == "sent"
    assert db.get(NotificationDelivery, delivery.id).status == NotificationStatus.SENT
    assert messaging.calls[-1][0] == "U-historical"
    assert db.scalar(select(AuditLog).where(AuditLog.action == "bill_notification_retried"))
    assert (
        client.post(f"/admin/notifications/{delivery.id}/retry", headers=headers(admin)).status_code
        == 409
    )
    assert (
        client.post(
            f"/admin/notifications/{delivery.id}/resend", headers=headers(successor)
        ).status_code
        == 403
    )
    assert client.get("/admin/notifications", headers=headers(successor)).status_code == 403


def test_draft_bill_never_creates_a_notification(client, db, monkeypatch):
    admin, _, _, cycle_id = setup_finalizable_cycle(client, db)
    messaging = StubMessagingClient(succeeds=True)
    monkeypatch.setattr("app.billing.get_line_messaging_client", lambda: messaging)

    assert db.scalars(select(NotificationDelivery)).all() == []
    assert messaging.calls == []
    assert (
        client.get(f"/admin/billing-cycles/{cycle_id}", headers=headers(admin)).json()["status"]
        == "draft"
    )


def test_missing_messaging_configuration_does_not_undo_finalization(client, db, monkeypatch):
    admin, _, _, cycle_id = setup_finalizable_cycle(client, db)
    monkeypatch.setenv("LINE_MESSAGING_CHANNEL_ACCESS_TOKEN", "")
    monkeypatch.setenv("LINE_MINI_APP_URL", "")
    get_settings.cache_clear()
    monkeypatch.setattr("app.billing.get_line_messaging_client", LineMessagingClient)

    finalized = client.post(f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin))

    assert finalized.status_code == 200
    assert finalized.json()["status"] == "finalized"
    delivery = db.scalar(select(NotificationDelivery))
    assert delivery.status == NotificationStatus.FAILED
    assert delivery.failure_code == "unavailable"
    assert delivery.safe_failure_message == "LINE Messaging API is not configured"
