from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import DataError, IntegrityError

from alembic import command
from app.core.security import hash_password
from app.models import Room, RoomAssignment, User, UserRole

pytestmark = pytest.mark.integration


def resident(name):
    return User(
        username=name,
        full_name=name,
        password_hash=hash_password("temporary-password"),
        role=UserRole.RESIDENT,
    )


def test_migration_round_trip(migrated_engine):
    engine, cfg = migrated_engine
    assert {
        "users",
        "rooms",
        "room_assignment",
        "audit_logs",
        "meters",
        "meter_readings",
        "billing_rates",
        "billing_cycles",
        "bills",
        "bill_issues",
        "notification_deliveries",
        "payment_records",
        "maintenance_requests",
        "alembic_version",
    } == set(inspect(engine).get_table_names())
    notification_columns = {
        column["name"] for column in inspect(engine).get_columns("notification_deliveries")
    }
    assert {"attempt_count", "resend_count"} <= notification_columns
    with engine.connect() as conn:
        assert (
            conn.scalar(text("SELECT version_num FROM alembic_version"))
            == "0010_maintenance_requests"
        )
    command.downgrade(cfg, "base")
    assert inspect(engine).get_table_names() == ["alembic_version"]
    command.upgrade(cfg, "head")
    command.check(cfg)


def test_occupancy_history_and_defaults(db):
    first, second, room = resident("first"), resident("second"), Room(room_number="101", floor=1)
    db.add_all([first, second, room])
    db.flush()
    assert first.is_active and first.must_change_password and room.is_active
    assert first.created_at.tzinfo is not None and first.updated_at.tzinfo is not None
    assert first.line_user_id is None
    assert "resident_id" not in Room.__table__.c
    old = RoomAssignment(room=room, resident=first)
    db.add(old)
    db.flush()
    old.move_out_at = datetime.now(UTC)
    db.flush()
    db.add(RoomAssignment(room=room, resident=second))
    db.flush()
    assert (
        len(db.scalars(select(RoomAssignment).where(RoomAssignment.room_id == room.id)).all()) == 2
    )


@pytest.mark.parametrize(
    "conflict", ["room", "resident", "dates", "foreign_key", "delete_room", "delete_user"]
)
def test_assignment_constraints(db, conflict):
    first, second = resident("first"), resident("second")
    room, other = Room(room_number="101", floor=1), Room(room_number="102", floor=1)
    db.add_all([first, second, room, other])
    db.flush()
    db.add(RoomAssignment(room_id=room.id, resident_id=first.id))
    db.flush()
    with pytest.raises(IntegrityError), db.begin_nested():
        if conflict == "delete_room":
            db.delete(room)
        elif conflict == "delete_user":
            db.delete(first)
        elif conflict == "room":
            db.add(RoomAssignment(room_id=room.id, resident_id=second.id))
        elif conflict == "resident":
            db.add(RoomAssignment(room_id=other.id, resident_id=first.id))
        elif conflict == "foreign_key":
            db.add(RoomAssignment(room_id=999999, resident_id=second.id))
        else:
            now = datetime.now(UTC)
            db.add(
                RoomAssignment(
                    room_id=other.id,
                    resident_id=second.id,
                    move_in_at=now,
                    move_out_at=now - timedelta(days=1),
                )
            )
        db.flush()


@pytest.mark.parametrize("kind", ["username", "room_number", "role"])
def test_identity_constraints(db, kind):
    db.add_all([resident("same"), Room(room_number="101", floor=1)])
    db.flush()
    expected_error = DataError if kind == "role" else IntegrityError
    with pytest.raises(expected_error), db.begin_nested():
        if kind == "username":
            db.add(resident("same"))
        elif kind == "room_number":
            db.add(Room(room_number="101", floor=2))
        else:
            db.execute(
                text(
                    "INSERT INTO users (username, full_name, password_hash, role) VALUES ('bad', 'Bad', 'unused', 'invalid')"
                )
            )
        db.flush()
