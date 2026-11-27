"""Deterministic, draft-only billing calculations.

Billing deliberately reads only administrator-verified meter values. OCR output is
evidence for verification and is never an input to these calculations.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session

from app.models import (
    Bill,
    BillCalculationStatus,
    BillingCycle,
    BillingCycleStatus,
    BillingRate,
    BillIssue,
    BillStatus,
    Meter,
    MeterReading,
    MeterType,
    Room,
    RoomAssignment,
    User,
    VerificationStatus,
)

MONEY = Decimal("0.01")


class BillingGenerationError(Exception):
    pass


@dataclass
class UtilityValues:
    previous: Decimal | None
    current: Decimal | None
    usage: Decimal | None
    issues: list[tuple[str, str]]
    previous_reading_id: int | None = None
    current_reading_id: int | None = None


def money(value: Decimal) -> Decimal:
    return value.quantize(MONEY, rounding=ROUND_HALF_UP)


def effective_rate(db: Session, cycle: BillingCycle) -> BillingRate | None:
    """Return the one rate applicable at the cycle end, or no rate.

    The rate API rejects overlapping effective ranges. Ordering still makes the
    selection deterministic should old, manually inserted data overlap.
    """
    return db.scalar(
        select(BillingRate)
        .where(
            BillingRate.effective_from <= cycle.period_end,
            or_(BillingRate.effective_to.is_(None), BillingRate.effective_to >= cycle.period_end),
        )
        .order_by(BillingRate.effective_from.desc(), BillingRate.id.desc())
    )


def occupant_at_cycle_end(db: Session, room_id: int, cycle: BillingCycle) -> RoomAssignment | None:
    return db.scalar(
        select(RoomAssignment)
        .where(
            RoomAssignment.room_id == room_id,
            RoomAssignment.move_in_at <= cycle.period_end,
            or_(
                RoomAssignment.move_out_at.is_(None),
                RoomAssignment.move_out_at >= cycle.period_end,
            ),
        )
        .order_by(
            RoomAssignment.move_in_at.desc(),
            RoomAssignment.id.desc(),
        )
    )


def trusted_readings_statement(meter_id: int):
    return select(MeterReading).where(
        MeterReading.meter_id == meter_id,
        MeterReading.verified_value.is_not(None),
        MeterReading.verification_status.in_(
            [VerificationStatus.APPROVED, VerificationStatus.CORRECTED]
        ),
    )


def utility_values(
    db: Session, room: Room, cycle: BillingCycle, meter_type: MeterType
) -> UtilityValues:
    """Select the period reading and its baseline for exactly one meter.

    A meter change during a cycle is explicitly blocked instead of attempting to
    bridge separate counters. Current readings must occur in the billing period;
    the baseline is the latest verified reading before that period.
    """
    meters = db.scalars(
        select(Meter)
        .where(
            Meter.room_id == room.id,
            Meter.type == meter_type,
            or_(Meter.installed_at.is_(None), Meter.installed_at <= cycle.period_end),
            or_(Meter.retired_at.is_(None), Meter.retired_at >= cycle.period_start),
        )
        .order_by(Meter.id)
    ).all()
    label = meter_type.value
    if not meters:
        return UtilityValues(
            None,
            None,
            None,
            [(f"missing_{label}_meter", f"No {label} meter covers this billing period.")],
        )
    if len(meters) != 1:
        return UtilityValues(
            None,
            None,
            None,
            [
                (
                    f"{label}_meter_replaced_during_period",
                    f"More than one {label} meter covers this billing period; review the replacement manually.",
                )
            ],
        )

    meter = meters[0]
    current = db.scalar(
        trusted_readings_statement(meter.id)
        .where(
            MeterReading.captured_at >= cycle.period_start,
            MeterReading.captured_at <= cycle.period_end,
        )
        .order_by(MeterReading.captured_at.desc(), MeterReading.id.desc())
    )
    if current is None:
        return UtilityValues(
            None,
            None,
            None,
            [
                (
                    f"missing_{label}_current_reading",
                    f"No verified {label} reading exists in this billing period.",
                )
            ],
        )
    previous = db.scalar(
        trusted_readings_statement(meter.id)
        .where(MeterReading.captured_at < cycle.period_start)
        .order_by(MeterReading.captured_at.desc(), MeterReading.id.desc())
    )
    if previous is None:
        return UtilityValues(
            None,
            current.verified_value,
            None,
            [
                (
                    f"missing_{label}_previous_reading",
                    f"No verified {label} baseline exists before this billing period.",
                )
            ],
        )
    usage = current.verified_value - previous.verified_value
    if usage < 0:
        return UtilityValues(
            previous.verified_value,
            current.verified_value,
            None,
            [
                (
                    f"negative_{label}_usage",
                    f"Verified {label} reading is lower than its billing baseline.",
                )
            ],
        )
    return UtilityValues(
        previous.verified_value,
        current.verified_value,
        usage,
        [],
        previous.id,
        current.id,
    )


def generate_bills(db: Session, cycle: BillingCycle) -> list[Bill]:
    if cycle.status == BillingCycleStatus.FINALIZED:
        raise BillingGenerationError("Finalized billing cycles cannot be regenerated")

    rate = effective_rate(db, cycle)
    rooms = db.scalars(select(Room).where(Room.is_active).order_by(Room.id)).all()
    generated: list[Bill] = []
    for room in rooms:
        bill = db.scalar(
            select(Bill).where(Bill.billing_cycle_id == cycle.id, Bill.room_id == room.id)
        )
        if bill is None:
            bill = Bill(
                billing_cycle_id=cycle.id,
                room_id=room.id,
                room_number_snapshot=room.room_number,
                room_rent=room.monthly_rent,
                fixed_fees=Decimal("0"),
            )
            db.add(bill)
            db.flush()
        else:
            db.execute(delete(BillIssue).where(BillIssue.bill_id == bill.id))

        issues: list[tuple[str, str]] = []
        assignment = occupant_at_cycle_end(db, room.id, cycle)
        bill.room_number_snapshot = room.room_number
        bill.room_rent = room.monthly_rent
        bill.status = BillStatus.DRAFT
        bill.finalized_at = None
        if assignment is None:
            bill.resident_id = None
            bill.resident_name_snapshot = None
            issues.append(
                ("missing_resident", "No resident assignment overlaps this billing period.")
            )
        else:
            resident = db.get(User, assignment.resident_id)
            bill.resident_id = assignment.resident_id
            bill.resident_name_snapshot = resident.full_name if resident else None
            if resident is None:
                issues.append(("missing_resident", "The assigned resident record is unavailable."))

        electricity = utility_values(db, room, cycle, MeterType.ELECTRICITY)
        water = utility_values(db, room, cycle, MeterType.WATER)
        bill.electricity_previous = electricity.previous
        bill.electricity_previous_reading_id = electricity.previous_reading_id
        bill.electricity_current = electricity.current
        bill.electricity_current_reading_id = electricity.current_reading_id
        bill.electricity_usage = electricity.usage
        bill.water_previous = water.previous
        bill.water_previous_reading_id = water.previous_reading_id
        bill.water_current = water.current
        bill.water_current_reading_id = water.current_reading_id
        bill.water_usage = water.usage
        issues.extend(electricity.issues)
        issues.extend(water.issues)

        if rate is None:
            bill.electricity_rate = None
            bill.water_rate = None
            bill.fixed_fees = Decimal("0")
            issues.append(
                ("missing_rate", "No billing rate applies at the end of this billing period.")
            )
        else:
            bill.electricity_rate = rate.electricity_rate
            bill.water_rate = rate.water_rate
            bill.fixed_fees = rate.fixed_fees

        if issues:
            bill.electricity_amount = None
            bill.water_amount = None
            bill.total_amount = None
            bill.calculation_status = BillCalculationStatus.REQUIRES_REVIEW
        else:
            bill.electricity_amount = money(electricity.usage * bill.electricity_rate)
            bill.water_amount = money(water.usage * bill.water_rate)
            bill.total_amount = money(
                bill.room_rent + bill.fixed_fees + bill.electricity_amount + bill.water_amount
            )
            bill.calculation_status = BillCalculationStatus.READY
        for code, message in issues:
            db.add(BillIssue(bill_id=bill.id, code=code, message=message, is_blocking=True))
        generated.append(bill)

    db.flush()
    cycle.status = (
        BillingCycleStatus.REVIEW
        if any(bill.calculation_status != BillCalculationStatus.READY for bill in generated)
        else BillingCycleStatus.DRAFT
    )
    return generated


def finalize_cycle(db: Session, cycle: BillingCycle, admin: User, finalized_at) -> list[Bill]:
    if cycle.status == BillingCycleStatus.FINALIZED:
        raise BillingGenerationError("Billing cycle is already finalized")
    bills = db.scalars(
        select(Bill).where(Bill.billing_cycle_id == cycle.id).order_by(Bill.id)
    ).all()
    if not bills:
        raise BillingGenerationError("Generate draft bills before finalizing the billing cycle")
    if any(bill.calculation_status != BillCalculationStatus.READY for bill in bills):
        raise BillingGenerationError(
            "Resolve every blocking bill issue before finalizing the billing cycle"
        )
    for bill in bills:
        bill.status = BillStatus.ISSUED
        bill.finalized_at = finalized_at
    cycle.status = BillingCycleStatus.FINALIZED
    cycle.finalized_at = finalized_at
    cycle.finalized_by = admin.id
    return bills
