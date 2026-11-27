"""Explicit fictional showcase data seeding; never invoked by application startup."""

import secrets
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.db import get_engine
from app.models import (
    BillingRate,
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

ROOM_NUMBER = "201"
RESIDENT_USERNAME = "demo-resident-201"
ELECTRICITY_SERIAL = "DEMO-201-ELECTRICITY"
WATER_SERIAL = "DEMO-201-WATER"
SEPTEMBER_START = datetime(2026, 9, 1, tzinfo=UTC)
BASELINE_CAPTURED_AT = datetime(2026, 8, 31, 12, tzinfo=UTC)
CURRENT_CAPTURED_AT = datetime(2026, 9, 13, 12, tzinfo=UTC)


class DemoSeedRefused(RuntimeError):
    """Raised before any writes when a database could contain conflicting real data."""


def seed_demo_data(session: Session) -> dict[str, int]:
    """Create one coherent, unbilled fictional September 2026 billing scenario."""
    conflicts = {
        "room": session.scalar(select(Room.id).where(Room.room_number == ROOM_NUMBER)),
        "resident": session.scalar(select(User.id).where(User.username == RESIDENT_USERNAME)),
        "electricity meter": session.scalar(
            select(Meter.id).where(Meter.serial_number == ELECTRICITY_SERIAL)
        ),
        "water meter": session.scalar(select(Meter.id).where(Meter.serial_number == WATER_SERIAL)),
        "September 2026 rate": session.scalar(
            select(BillingRate.id).where(BillingRate.effective_from == SEPTEMBER_START)
        ),
    }
    existing = [label for label, value in conflicts.items() if value is not None]
    if existing:
        raise DemoSeedRefused(
            "Demo data was not seeded because conflicting records already exist: "
            + ", ".join(existing)
            + ". No changes were made."
        )

    room = Room(room_number=ROOM_NUMBER, floor=2, monthly_rent=Decimal("2500.00"))
    resident = User(
        username=RESIDENT_USERNAME,
        full_name="Demo Resident 201 (Fictional)",
        password_hash=hash_password(secrets.token_urlsafe(32)),
        role=UserRole.RESIDENT,
        must_change_password=True,
    )
    session.add_all([room, resident])
    session.flush()
    session.add(
        RoomAssignment(
            room_id=room.id,
            resident_id=resident.id,
            move_in_at=datetime(2026, 8, 1, tzinfo=UTC),
        )
    )
    electricity = Meter(
        room_id=room.id,
        type=MeterType.ELECTRICITY,
        serial_number=ELECTRICITY_SERIAL,
        installed_at=datetime(2026, 7, 1, tzinfo=UTC),
    )
    water = Meter(
        room_id=room.id,
        type=MeterType.WATER,
        serial_number=WATER_SERIAL,
        installed_at=datetime(2026, 7, 1, tzinfo=UTC),
    )
    rate = BillingRate(
        electricity_rate=Decimal("5.0000"),
        water_rate=Decimal("7.0000"),
        fixed_fees=Decimal("0.00"),
        effective_from=SEPTEMBER_START,
    )
    session.add_all([electricity, water, rate])
    session.flush()
    readings = (
        (electricity, BASELINE_CAPTURED_AT, Decimal("50.000"), "electricity-baseline"),
        (electricity, CURRENT_CAPTURED_AT, Decimal("66.000"), "electricity-current"),
        (water, BASELINE_CAPTURED_AT, Decimal("100.000"), "water-baseline"),
        (water, CURRENT_CAPTURED_AT, Decimal("106.000"), "water-current"),
    )
    for meter, captured_at, value, label in readings:
        session.add(
            MeterReading(
                meter_id=meter.id,
                captured_at=captured_at,
                source=ReadingSource.MANUAL,
                raw_image_key=f"raw/demo-seed-{label}.jpg",
                raw_image_content_type="image/jpeg",
                verified_value=value,
                verification_status=VerificationStatus.APPROVED,
                verified_at=CURRENT_CAPTURED_AT,
            )
        )
    session.commit()
    return {
        "room_id": room.id,
        "resident_id": resident.id,
        "electricity_meter_id": electricity.id,
        "water_meter_id": water.id,
        "billing_rate_id": rate.id,
    }


def main() -> int:
    settings = get_settings()
    if not settings.demo_serve_frontend:
        print("Refused: enable DEMO_SERVE_FRONTEND=true before running the fictional demo seeder.")
        return 2
    with Session(get_engine()) as session:
        try:
            created = seed_demo_data(session)
        except DemoSeedRefused as error:
            print(f"Refused: {error}")
            return 2
    print(
        "Created fictional demo data: Room 201, demo resident, two active meters, "
        "four approved readings, and one September 2026 billing rate."
    )
    print("No billing cycle or bill was created or finalized.")
    print("Created record IDs: " + ", ".join(f"{key}={value}" for key, value in created.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
