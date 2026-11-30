from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.core.security import create_access_token, hash_password
from app.models import (
    Bill,
    BillingCycle,
    BillingCycleStatus,
    BillStatus,
    Meter,
    MeterReading,
    MeterType,
    ReadingSource,
    Room,
    RoomAssignment,
    User,
    UserRole,
    VerificationStatus,
)

pytestmark = pytest.mark.integration


def headers(user):
    return {"Authorization": f"Bearer {create_access_token(user)}"}


def resident(name):
    return User(
        username=name,
        full_name=name.title(),
        password_hash=hash_password("resident-secure-password"),
        role=UserRole.RESIDENT,
        must_change_password=False,
    )


def issued_bill(db, room, resident_user, year, month, usage="12.000"):
    cycle = BillingCycle(
        year=year,
        month=month,
        period_start=datetime(year, month, 1, tzinfo=UTC),
        period_end=datetime(year, month, 28, tzinfo=UTC),
        status=BillingCycleStatus.FINALIZED,
        finalized_at=datetime(year, month, 28, tzinfo=UTC),
    )
    db.add(cycle)
    db.flush()
    bill = Bill(
        billing_cycle_id=cycle.id,
        room_id=room.id,
        resident_id=resident_user.id,
        resident_name_snapshot=resident_user.full_name,
        room_number_snapshot=room.room_number,
        electricity_usage=Decimal(usage),
        water_usage=Decimal("3.000"),
        room_rent=Decimal("1000.00"),
        fixed_fees=Decimal("0.00"),
        total_amount=Decimal("1100.00"),
        status=BillStatus.ISSUED,
        finalized_at=cycle.finalized_at,
    )
    db.add(bill)
    db.flush()
    return bill


def test_profile_room_and_empty_room_are_resident_scoped(client, db):
    alice, bob = resident("alice"), resident("bob")
    room = Room(room_number="305", floor=3)
    db.add_all([alice, bob, room])
    db.flush()
    db.add(RoomAssignment(room_id=room.id, resident_id=alice.id, move_in_at=datetime.now(UTC)))
    db.commit()
    response = client.get("/resident/me", headers=headers(alice))
    assert response.status_code == 200
    assert response.json() == {
        "id": alice.id,
        "username": "alice",
        "full_name": "Alice",
        "must_change_password": False,
        "line_linked": False,
        "current_room": response.json()["current_room"],
    }
    assert response.json()["current_room"]["room_number"] == "305"
    assert "password_hash" not in str(response.json()) and "audit" not in str(response.json())
    assert client.get("/resident/room", headers=headers(bob)).json() is None


def test_historical_bill_ownership_hides_drafts_and_other_occupants(client, db):
    alice, bob = resident("alice"), resident("bob")
    room = Room(room_number="305", floor=3)
    db.add_all([alice, bob, room])
    db.flush()
    old = RoomAssignment(
        room_id=room.id,
        resident_id=alice.id,
        move_in_at=datetime(2026, 1, 1, tzinfo=UTC),
        move_out_at=datetime(2026, 8, 31, tzinfo=UTC),
    )
    db.add(old)
    db.flush()
    db.add(
        RoomAssignment(
            room_id=room.id, resident_id=bob.id, move_in_at=datetime(2026, 9, 1, tzinfo=UTC)
        )
    )
    alice_bill = issued_bill(db, room, alice, 2026, 8)
    bob_bill = issued_bill(db, room, bob, 2026, 9)
    draft_cycle = BillingCycle(
        year=2026,
        month=10,
        period_start=datetime(2026, 10, 1, tzinfo=UTC),
        period_end=datetime(2026, 10, 28, tzinfo=UTC),
    )
    db.add(draft_cycle)
    db.flush()
    draft_bill = Bill(
        billing_cycle_id=draft_cycle.id,
        room_id=room.id,
        resident_id=bob.id,
        room_number_snapshot="305",
        room_rent=Decimal("1"),
        fixed_fees=Decimal("0"),
        status=BillStatus.DRAFT,
    )
    db.add(draft_bill)
    db.commit()
    assert [
        item["id"] for item in client.get("/resident/bills", headers=headers(alice)).json()
    ] == [alice_bill.id]
    assert [item["id"] for item in client.get("/resident/bills", headers=headers(bob)).json()] == [
        bob_bill.id
    ]
    assert client.get(f"/resident/bills/{bob_bill.id}", headers=headers(alice)).status_code == 404
    assert client.get(f"/resident/bills/{alice_bill.id}", headers=headers(bob)).status_code == 404
    assert client.get(f"/resident/bills/{draft_bill.id}", headers=headers(bob)).status_code == 404


def test_usage_history_is_finalized_snapshot_limited_and_private(client, db):
    alice, bob = resident("alice"), resident("bob")
    room = Room(room_number="306", floor=3)
    db.add_all([alice, bob, room])
    db.flush()
    for month in range(1, 8):
        issued_bill(db, room, alice, 2026, month, f"{month}.000")
    issued_bill(db, room, bob, 2026, 8, "99.000")
    db.commit()
    history = client.get("/resident/usage-history", headers=headers(alice)).json()
    assert len(history) == 6
    assert [entry["month"] for entry in history] == [2, 3, 4, 5, 6, 7]
    assert history[-1]["electricity_usage"] == "7.000"
    assert all(entry["electricity_usage"] != "99.000" for entry in history)


def test_evidence_images_are_limited_to_bill_reading_references(client, db, image_storage):
    alice, bob = resident("alice"), resident("bob")
    room = Room(room_number="307", floor=3)
    db.add_all([alice, bob, room])
    db.flush()
    meter = Meter(room_id=room.id, type=MeterType.ELECTRICITY)
    db.add(meter)
    db.flush()

    def reading(key):
        return MeterReading(
            meter_id=meter.id,
            captured_at=datetime.now(UTC),
            source=ReadingSource.MANUAL,
            raw_image_key=key,
            raw_image_content_type="image/jpeg",
            verified_value=Decimal("10.000"),
            verification_status=VerificationStatus.APPROVED,
        )

    previous, current, unrelated = (
        reading("raw/previous.jpg"),
        reading("raw/current.jpg"),
        reading("raw/unrelated.jpg"),
    )
    db.add_all([previous, current, unrelated])
    db.flush()
    for key in (previous.raw_image_key, current.raw_image_key, unrelated.raw_image_key):
        path = image_storage.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"image")
    bill = issued_bill(db, room, alice, 2026, 1)
    bill.electricity_previous_reading_id = previous.id
    bill.electricity_current_reading_id = current.id
    db.commit()
    evidence = client.get(f"/resident/bills/{bill.id}/meter-evidence", headers=headers(alice))
    assert evidence.status_code == 200
    assert "raw/" not in str(evidence.json()) and "ocr" not in str(evidence.json())
    image_url = evidence.json()["electricity"]["current"]["image_url"]
    assert client.get(image_url, headers=headers(alice)).status_code == 200
    assert (
        client.get(
            f"/resident/bills/{bill.id}/meter-evidence/{unrelated.id}/image", headers=headers(alice)
        ).status_code
        == 404
    )
    assert client.get(image_url, headers=headers(bob)).status_code == 404
    assert (
        client.get(
            f"/admin/meter-readings/{current.id}/image/raw", headers=headers(alice)
        ).status_code
        == 403
    )
    alice.is_active = False
    db.commit()
    assert client.get("/resident/me", headers=headers(alice)).status_code == 401
