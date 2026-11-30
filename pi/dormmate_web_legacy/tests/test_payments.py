from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import select
from test_billing import END, create_rate_and_cycle, headers, setup_room, verified_reading

from app.core.config import get_settings
from app.core.security import hash_password
from app.models import AuditLog, PaymentRecord, PaymentStatus, RoomAssignment, User, UserRole
from app.promptpay import PromptPayQrService

pytestmark = pytest.mark.integration


def finalized_bill(client, db, room_number="801"):
    admin, resident, room, electricity, water = setup_room(db, room_number)
    for meter, previous, current in ((electricity, "1.000", "3.000"), (water, "4.000", "7.000")):
        verified_reading(db, meter, datetime(2025, 12, 31, tzinfo=UTC), Decimal(previous))
        verified_reading(db, meter, END, Decimal(current))
    db.commit()
    cycle_id = create_rate_and_cycle(client, admin)
    generated = client.post(f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin))
    bill_id = generated.json()["bills"][0]["id"]
    assert (
        client.post(
            f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin)
        ).status_code
        == 200
    )
    return admin, resident, room, bill_id


def promptpay(monkeypatch):
    monkeypatch.setenv("PROMPTPAY_PROXY_TYPE", "phone")
    monkeypatch.setenv("PROMPTPAY_PROXY_VALUE", "0812345678")
    get_settings.cache_clear()


def test_finalized_payment_uses_bill_snapshot_and_admin_confirmation(client, db, monkeypatch):
    promptpay(monkeypatch)
    admin, resident, _, bill_id = finalized_bill(client, db)
    payment = db.scalar(select(PaymentRecord).where(PaymentRecord.bill_id == bill_id))
    assert payment.status == PaymentStatus.UNPAID
    assert payment.amount == Decimal("1061.00")
    own = client.get(f"/resident/bills/{bill_id}/payment", headers=headers(resident))
    assert own.status_code == 200
    assert own.json() == {
        "bill_id": bill_id,
        "total_amount": "1061.00",
        "status": "unpaid",
        "paid_at": None,
        "qr_available": True,
    }
    qr = client.get(f"/resident/bills/{bill_id}/promptpay-qr", headers=headers(resident))
    assert qr.status_code == 200 and qr.headers["content-type"] == "image/png"
    payload = PromptPayQrService().generate_payload(payment.amount)
    assert "54071061.00" in payload
    assert "0812345678" not in own.text

    rejected_override = client.post(
        f"/admin/bills/{bill_id}/mark-paid",
        headers=headers(admin),
        json={"reference_note": "Counter receipt 101", "amount": "0.01"},
    )
    assert rejected_override.status_code == 422
    paid = client.post(
        f"/admin/bills/{bill_id}/mark-paid",
        headers=headers(admin),
        json={"reference_note": "Counter receipt 101"},
    )
    assert paid.status_code == 200
    assert paid.json()["amount"] == "1061.00"
    assert paid.json()["status"] == "paid"
    assert paid.json()["confirmed_by"] == admin.id
    assert paid.json()["paid_at"] is not None
    assert db.scalar(select(AuditLog).where(AuditLog.action == "payment_marked_paid"))
    repeated = client.post(f"/admin/bills/{bill_id}/mark-paid", headers=headers(admin))
    assert repeated.status_code == 200 and repeated.json()["id"] == paid.json()["id"]
    assert (
        client.get(f"/resident/bills/{bill_id}/promptpay-qr", headers=headers(resident)).status_code
        == 409
    )


def test_payment_and_qr_are_historically_resident_scoped(client, db, monkeypatch):
    promptpay(monkeypatch)
    admin, first, room, bill_id = finalized_bill(client, db, "802")
    first_assignment = db.scalar(
        select(RoomAssignment).where(RoomAssignment.resident_id == first.id)
    )
    first_assignment.move_out_at = datetime(2026, 2, 1, tzinfo=UTC)
    second = User(
        username="payment-successor",
        full_name="Payment Successor",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    db.add(second)
    db.flush()
    db.add(
        RoomAssignment(
            room_id=room.id, resident_id=second.id, move_in_at=datetime(2026, 2, 1, tzinfo=UTC)
        )
    )
    db.commit()
    assert (
        client.get(f"/resident/bills/{bill_id}/payment", headers=headers(first)).status_code == 200
    )
    assert (
        client.get(f"/resident/bills/{bill_id}/payment", headers=headers(second)).status_code == 404
    )
    assert (
        client.get(f"/resident/bills/{bill_id}/promptpay-qr", headers=headers(second)).status_code
        == 404
    )
    assert (
        client.post(f"/admin/bills/{bill_id}/mark-paid", headers=headers(second)).status_code == 403
    )
    assert (
        client.post(f"/admin/bills/{bill_id}/mark-paid", headers=headers(admin)).status_code == 200
    )


def test_draft_bill_cannot_be_paid_and_missing_configuration_is_safe(client, db, monkeypatch):
    admin, resident, _, electricity, water = setup_room(db, "803")
    for meter in (electricity, water):
        verified_reading(db, meter, datetime(2025, 12, 31, tzinfo=UTC), Decimal("1.000"))
        verified_reading(db, meter, END, Decimal("2.000"))
    db.commit()
    cycle_id = create_rate_and_cycle(client, admin)
    draft_id = client.post(
        f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin)
    ).json()["bills"][0]["id"]
    assert (
        client.post(f"/admin/bills/{draft_id}/mark-paid", headers=headers(admin)).status_code == 409
    )
    assert (
        client.get(f"/resident/bills/{draft_id}/payment", headers=headers(resident)).status_code
        == 404
    )
    monkeypatch.setenv("PROMPTPAY_PROXY_TYPE", "")
    monkeypatch.setenv("PROMPTPAY_PROXY_VALUE", "")
    get_settings.cache_clear()
    assert (
        client.post(
            f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin)
        ).status_code
        == 200
    )
    payment = client.get(f"/resident/bills/{draft_id}/payment", headers=headers(resident))
    assert payment.status_code == 200 and payment.json()["qr_available"] is False
    qr = client.get(f"/resident/bills/{draft_id}/promptpay-qr", headers=headers(resident))
    assert qr.status_code == 503
    assert "PromptPay is not configured" in qr.json()["detail"]
