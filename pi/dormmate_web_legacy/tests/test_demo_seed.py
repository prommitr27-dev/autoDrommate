from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import select

from app.billing_service import generate_bills
from app.demo_seed import DemoSeedRefused, seed_demo_data
from app.models import (
    Bill,
    BillingCycle,
    BillingRate,
    Meter,
    MeterReading,
    Room,
    RoomAssignment,
    User,
)

pytestmark = pytest.mark.integration


def test_demo_seed_creates_unbilled_fictional_september_scenario(db):
    created = seed_demo_data(db)
    room = db.get(Room, created["room_id"])
    resident = db.get(User, created["resident_id"])
    assert room.room_number == "201"
    assert room.monthly_rent == Decimal("2500.00")
    assert resident.full_name == "Demo Resident 201 (Fictional)"
    assert resident.must_change_password is True
    assert db.scalars(select(RoomAssignment).where(RoomAssignment.room_id == room.id)).one()
    assert len(db.scalars(select(Meter).where(Meter.room_id == room.id)).all()) == 2
    assert (
        len(db.scalars(select(MeterReading).join(Meter).where(Meter.room_id == room.id)).all()) == 4
    )
    assert db.scalar(
        select(BillingRate).where(BillingRate.effective_from == datetime(2026, 9, 1, tzinfo=UTC))
    )
    assert db.scalar(select(BillingCycle)) is None
    assert db.scalar(select(Bill)) is None

    cycle = BillingCycle(
        year=2026,
        month=9,
        period_start=datetime(2026, 9, 1, tzinfo=UTC),
        period_end=datetime(2026, 9, 30, 23, 59, 59, tzinfo=UTC),
    )
    db.add(cycle)
    db.flush()
    bill = generate_bills(db, cycle)[0]
    assert bill.electricity_previous == Decimal("50.000")
    assert bill.electricity_current == Decimal("66.000")
    assert bill.electricity_usage == Decimal("16.000")
    assert bill.water_previous == Decimal("100.000")
    assert bill.water_current == Decimal("106.000")
    assert bill.water_usage == Decimal("6.000")
    assert bill.total_amount == Decimal("2622.00")
    assert bill.status.value == "draft"


def test_demo_seed_refuses_without_modifying_existing_demo_records(db):
    seed_demo_data(db)
    with pytest.raises(DemoSeedRefused, match="No changes were made"):
        seed_demo_data(db)
    assert db.scalar(select(Room).where(Room.room_number == "201"))
