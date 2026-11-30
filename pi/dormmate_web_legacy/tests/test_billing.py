from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.core.security import create_access_token, hash_password
from app.models import (
    AuditLog,
    Bill,
    BillingRate,
    Meter,
    MeterReading,
    MeterType,
    OcrProcessingStatus,
    ReadingSource,
    Room,
    RoomAssignment,
    User,
    UserRole,
    VerificationStatus,
)

pytestmark = pytest.mark.integration

START = datetime(2026, 1, 1, tzinfo=UTC)
END = datetime(2026, 1, 31, 23, 59, tzinfo=UTC)


def headers(user):
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def setup_room(db, room_number="401"):
    admin = User(
        username=f"admin-{room_number}",
        full_name="Billing Admin",
        password_hash=hash_password("admin-secure-password"),
        role=UserRole.ADMIN,
        must_change_password=False,
    )
    resident = User(
        username=f"resident-{room_number}",
        full_name="Resident Snapshot",
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )
    room = Room(room_number=room_number, floor=4, monthly_rent=Decimal("1000.00"))
    db.add_all([admin, resident, room])
    db.flush()
    db.add(RoomAssignment(room_id=room.id, resident_id=resident.id, move_in_at=START))
    electricity = Meter(room_id=room.id, type=MeterType.ELECTRICITY)
    water = Meter(room_id=room.id, type=MeterType.WATER)
    db.add_all([electricity, water])
    db.flush()
    return admin, resident, room, electricity, water


def verified_reading(db, meter, captured_at, value, ocr_value=Decimal("999.000")):
    db.add(
        MeterReading(
            meter_id=meter.id,
            captured_at=captured_at,
            source=ReadingSource.MANUAL,
            raw_image_key=f"test/{meter.id}-{captured_at.isoformat()}.jpg",
            raw_image_content_type="image/jpeg",
            ocr_value=ocr_value,
            ocr_processing_status=OcrProcessingStatus.SUCCEEDED,
            verified_value=value,
            verification_status=VerificationStatus.CORRECTED,
        )
    )


def create_rate_and_cycle(client, admin):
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
    return cycle.json()["id"]


def test_generation_uses_verified_values_decimal_snapshots_and_is_idempotent(client, db):
    admin, _, room, electricity, water = setup_room(db)
    verified_reading(db, electricity, datetime(2025, 12, 31, tzinfo=UTC), Decimal("100.000"))
    verified_reading(db, electricity, END, Decimal("120.000"))
    verified_reading(db, water, datetime(2025, 12, 31, tzinfo=UTC), Decimal("40.000"))
    verified_reading(db, water, END, Decimal("50.000"))
    db.commit()
    cycle_id = create_rate_and_cycle(client, admin)

    generated = client.post(f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin))
    assert generated.status_code == 200, generated.text
    bill = generated.json()["bills"][0]
    assert bill["electricity"]["usage"] == "20.000"
    assert bill["water"]["usage"] == "10.000"
    assert bill["electricity"]["amount"] == "100.00"
    assert bill["water"]["amount"] == "70.00"
    assert bill["total_amount"] == "1200.00"
    assert bill["resident_name_snapshot"] == "Resident Snapshot"
    bill_id = bill["id"]

    again = client.post(f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin))
    assert again.status_code == 200
    assert len(again.json()["bills"]) == 1
    assert again.json()["bills"][0]["id"] == bill_id
    assert db.scalar(select(AuditLog).where(AuditLog.action == "billing_cycle_generated"))
    assert db.get(Bill, bill_id).room_id == room.id


def test_missing_unverified_and_negative_readings_block_finalization(client, db):
    admin, _, _, electricity, water = setup_room(db, "402")
    # Pending OCR values are deliberately ignored: only the corrected baseline counts.
    verified_reading(db, electricity, datetime(2025, 12, 31, tzinfo=UTC), Decimal("100.000"))
    verified_reading(db, electricity, END, Decimal("90.000"))
    verified_reading(db, water, datetime(2025, 12, 31, tzinfo=UTC), Decimal("20.000"))
    db.add(
        MeterReading(
            meter_id=water.id,
            captured_at=END,
            source=ReadingSource.MANUAL,
            raw_image_key="test/pending.jpg",
            raw_image_content_type="image/jpeg",
            ocr_value=Decimal("30.000"),
            ocr_processing_status=OcrProcessingStatus.SUCCEEDED,
            verification_status=VerificationStatus.PENDING,
        )
    )
    db.commit()
    cycle_id = create_rate_and_cycle(client, admin)
    response = client.post(f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin))
    assert response.status_code == 200
    codes = {issue["code"] for issue in response.json()["bills"][0]["issues"]}
    assert "negative_electricity_usage" in codes
    assert "missing_water_current_reading" in codes
    assert (
        client.post(
            f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin)
        ).status_code
        == 409
    )


def test_meter_replacement_during_cycle_is_a_blocking_issue(client, db):
    admin, _, room, electricity, water = setup_room(db, "403")
    electricity.installed_at = datetime(2025, 1, 1, tzinfo=UTC)
    electricity.retired_at = datetime(2026, 1, 15, tzinfo=UTC)
    replacement = Meter(
        room_id=room.id,
        type=MeterType.ELECTRICITY,
        is_active=False,
        installed_at=datetime(2026, 1, 15, tzinfo=UTC),
    )
    db.add(replacement)
    verified_reading(db, water, datetime(2025, 12, 31, tzinfo=UTC), Decimal("1.000"))
    verified_reading(db, water, END, Decimal("2.000"))
    db.commit()
    cycle_id = create_rate_and_cycle(client, admin)
    result = client.post(
        f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin)
    ).json()
    codes = {issue["code"] for issue in result["bills"][0]["issues"]}
    assert "electricity_meter_replaced_during_period" in codes


def test_finalized_bill_keeps_rate_rent_and_resident_snapshots(client, db):
    admin, resident, room, electricity, water = setup_room(db, "404")
    for meter, before, after in ((electricity, "1.000", "3.000"), (water, "4.000", "7.000")):
        verified_reading(db, meter, datetime(2025, 12, 31, tzinfo=UTC), Decimal(before))
        verified_reading(db, meter, END, Decimal(after))
    db.commit()
    cycle_id = create_rate_and_cycle(client, admin)
    generated = client.post(
        f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin)
    ).json()
    bill_id = generated["bills"][0]["id"]
    finalized = client.post(f"/admin/billing-cycles/{cycle_id}/finalize", headers=headers(admin))
    assert finalized.status_code == 200
    room.monthly_rent = Decimal("2500.00")
    resident.full_name = "Changed Name"
    db.scalar(select(BillingRate)).electricity_rate = Decimal("99.0000")
    db.commit()
    bill = client.get(f"/admin/bills/{bill_id}", headers=headers(admin)).json()
    assert bill["status"] == "issued"
    assert bill["room_rent"] == "1000.00"
    assert bill["electricity"]["rate"] == "5.0000"
    assert bill["resident_name_snapshot"] == "Resident Snapshot"
    assert (
        client.post(
            f"/admin/billing-cycles/{cycle_id}/generate", headers=headers(admin)
        ).status_code
        == 409
    )
    assert db.scalar(select(AuditLog).where(AuditLog.action == "billing_cycle_finalized"))
