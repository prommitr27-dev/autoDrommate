"""Resident-scoped views derived exclusively from the authenticated user."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.audit import audit
from app.auth import require_password_changed
from app.db import get_db
from app.line_identity import LineIdentityVerifier, get_line_identity_verifier
from app.models import (
    Bill,
    BillingCycle,
    BillingCycleStatus,
    BillStatus,
    MeterReading,
    PaymentRecord,
    PaymentStatus,
    RoomAssignment,
    User,
    UserRole,
)
from app.payments import ensure_payment
from app.promptpay import PromptPayConfigurationError, PromptPayQrService, get_promptpay_service
from app.storage import MeterImageStorage, get_meter_image_storage

router = APIRouter(prefix="/resident", tags=["resident"])
DB = Annotated[Session, Depends(get_db)]
Storage = Annotated[MeterImageStorage, Depends(get_meter_image_storage)]


def resident_only(user: Annotated[User, Depends(require_password_changed)]) -> User:
    if user.role != UserRole.RESIDENT:
        raise HTTPException(403, "Resident access required")
    return user


Resident = Annotated[User, Depends(resident_only)]


class LineTokenRequest(BaseModel):
    id_token: SecretStr = Field(min_length=1, max_length=10000)


def current_assignment(db: Session, resident_id: int) -> RoomAssignment | None:
    return db.scalar(
        select(RoomAssignment)
        .where(RoomAssignment.resident_id == resident_id, RoomAssignment.move_out_at.is_(None))
        .options(joinedload(RoomAssignment.room))
    )


def owned_bill(db: Session, bill_id: int, resident_id: int) -> Bill:
    bill = db.scalar(
        select(Bill)
        .join(BillingCycle)
        .where(
            Bill.id == bill_id,
            Bill.resident_id == resident_id,
            Bill.status == BillStatus.ISSUED,
            BillingCycle.status == BillingCycleStatus.FINALIZED,
        )
        .options(joinedload(Bill.billing_cycle))
    )
    if bill is None:
        # Deliberately indistinguishable for missing, draft, and another resident's bill.
        raise HTTPException(404, "Bill not found")
    return bill


def bill_summary(bill: Bill) -> dict:
    return {
        "id": bill.id,
        "period_start": bill.billing_cycle.period_start,
        "period_end": bill.billing_cycle.period_end,
        "year": bill.billing_cycle.year,
        "month": bill.billing_cycle.month,
        "room_number": bill.room_number_snapshot,
        "total_amount": str(bill.total_amount),
        "electricity_usage": None
        if bill.electricity_usage is None
        else str(bill.electricity_usage),
        "water_usage": None if bill.water_usage is None else str(bill.water_usage),
        "issued_at": bill.finalized_at,
    }


def bill_detail(bill: Bill) -> dict:
    return {
        **bill_summary(bill),
        "resident_name": bill.resident_name_snapshot,
        "electricity": {
            "previous": None
            if bill.electricity_previous is None
            else str(bill.electricity_previous),
            "current": None if bill.electricity_current is None else str(bill.electricity_current),
            "usage": None if bill.electricity_usage is None else str(bill.electricity_usage),
            "rate": None if bill.electricity_rate is None else str(bill.electricity_rate),
            "amount": None if bill.electricity_amount is None else str(bill.electricity_amount),
        },
        "water": {
            "previous": None if bill.water_previous is None else str(bill.water_previous),
            "current": None if bill.water_current is None else str(bill.water_current),
            "usage": None if bill.water_usage is None else str(bill.water_usage),
            "rate": None if bill.water_rate is None else str(bill.water_rate),
            "amount": None if bill.water_amount is None else str(bill.water_amount),
        },
        "room_rent": str(bill.room_rent),
        "fixed_fees": str(bill.fixed_fees),
    }


def payment_summary(db: Session, bill: Bill) -> dict:
    payment = db.scalar(select(PaymentRecord).where(PaymentRecord.bill_id == bill.id))
    if payment is None:
        # Older issued bills are backfilled by migration; retain a safe fallback for interrupted upgrades.
        payment = ensure_payment(db, bill)
        db.commit()
    configured = True
    try:
        get_promptpay_service().receiver()
    except PromptPayConfigurationError:
        configured = False
    return {
        "bill_id": bill.id,
        "total_amount": str(payment.amount),
        "status": payment.status.value,
        "paid_at": payment.paid_at,
        "qr_available": configured and payment.status == PaymentStatus.UNPAID,
    }


@router.get("/me")
def me(db: DB, resident: Resident):
    assignment = current_assignment(db, resident.id)
    return {
        "id": resident.id,
        "username": resident.username,
        "full_name": resident.full_name,
        "must_change_password": resident.must_change_password,
        "line_linked": resident.line_user_id is not None,
        "current_room": None
        if assignment is None
        else {
            "room_number": assignment.room.room_number,
            "floor": assignment.room.floor,
            "move_in_at": assignment.move_in_at,
        },
    }


@router.get("/room")
def room(db: DB, resident: Resident):
    assignment = current_assignment(db, resident.id)
    return (
        None
        if assignment is None
        else {
            "room_number": assignment.room.room_number,
            "floor": assignment.room.floor,
            "move_in_at": assignment.move_in_at,
        }
    )


@router.post("/line/link", status_code=status.HTTP_204_NO_CONTENT)
def link_line(
    body: LineTokenRequest,
    db: DB,
    resident: Resident,
    verifier: Annotated[LineIdentityVerifier, Depends(get_line_identity_verifier)],
) -> Response:
    identity = verifier.verify_id_token(body.id_token.get_secret_value())
    resident.line_user_id = identity.line_user_id
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "LINE account is already linked") from None
    audit(db, resident, "resident_line_linked", resident_id=resident.id)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/line", status_code=status.HTTP_204_NO_CONTENT)
def unlink_line(db: DB, resident: Resident) -> Response:
    if resident.line_user_id is not None:
        resident.line_user_id = None
        audit(db, resident, "resident_line_unlinked", resident_id=resident.id)
        db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/bills")
def bills(db: DB, resident: Resident):
    rows = db.scalars(
        select(Bill)
        .join(BillingCycle)
        .where(
            Bill.resident_id == resident.id,
            Bill.status == BillStatus.ISSUED,
            BillingCycle.status == BillingCycleStatus.FINALIZED,
        )
        .options(joinedload(Bill.billing_cycle))
        .order_by(BillingCycle.year.desc(), BillingCycle.month.desc(), Bill.id.desc())
    ).all()
    return [bill_summary(bill) for bill in rows]


@router.get("/bills/{bill_id}")
def bill(bill_id: int, db: DB, resident: Resident):
    return bill_detail(owned_bill(db, bill_id, resident.id))


@router.get("/bills/{bill_id}/payment")
def payment(bill_id: int, db: DB, resident: Resident):
    return payment_summary(db, owned_bill(db, bill_id, resident.id))


@router.get("/bills/{bill_id}/promptpay-qr")
def promptpay_qr(
    bill_id: int,
    db: DB,
    resident: Resident,
    service: Annotated[PromptPayQrService, Depends(get_promptpay_service)],
):
    bill = owned_bill(db, bill_id, resident.id)
    payment = db.scalar(select(PaymentRecord).where(PaymentRecord.bill_id == bill.id))
    if payment is None:
        payment = ensure_payment(db, bill)
        db.commit()
    if payment.status == PaymentStatus.PAID:
        raise HTTPException(409, "This bill has already been confirmed paid")
    try:
        image = service.png(payment.amount)
    except PromptPayConfigurationError as error:
        raise HTTPException(503, str(error)) from None
    return Response(content=image, media_type="image/png")


@router.get("/usage-history")
def usage_history(db: DB, resident: Resident):
    rows = db.scalars(
        select(Bill)
        .join(BillingCycle)
        .where(
            Bill.resident_id == resident.id,
            Bill.status == BillStatus.ISSUED,
            BillingCycle.status == BillingCycleStatus.FINALIZED,
        )
        .options(joinedload(Bill.billing_cycle))
        .order_by(BillingCycle.year.desc(), BillingCycle.month.desc(), Bill.id.desc())
        .limit(6)
    ).all()
    return [
        {
            "year": bill.billing_cycle.year,
            "month": bill.billing_cycle.month,
            "period_start": bill.billing_cycle.period_start,
            "electricity_usage": None
            if bill.electricity_usage is None
            else str(bill.electricity_usage),
            "water_usage": None if bill.water_usage is None else str(bill.water_usage),
        }
        for bill in reversed(rows)
    ]


def evidence_reading(db: Session, bill: Bill, reading_id: int) -> MeterReading:
    allowed = {
        bill.electricity_previous_reading_id,
        bill.electricity_current_reading_id,
        bill.water_previous_reading_id,
        bill.water_current_reading_id,
    }
    if reading_id not in allowed:
        raise HTTPException(404, "Meter evidence not found")
    reading = db.scalar(
        select(MeterReading)
        .where(MeterReading.id == reading_id)
        .options(joinedload(MeterReading.meter))
    )
    if reading is None:
        raise HTTPException(404, "Meter evidence not found")
    return reading


@router.get("/bills/{bill_id}/meter-evidence")
def meter_evidence(bill_id: int, db: DB, resident: Resident, storage: Storage):
    bill = owned_bill(db, bill_id, resident.id)

    def item(reading_id: int | None):
        if reading_id is None:
            return None
        reading = evidence_reading(db, bill, reading_id)
        available = storage.exists(reading.raw_image_key)
        return {
            "reading_id": reading.id,
            "meter_type": reading.meter.type,
            "captured_at": reading.captured_at,
            "verified_value": str(reading.verified_value),
            "image_url": f"/resident/bills/{bill.id}/meter-evidence/{reading.id}/image"
            if available
            else None,
        }

    return {
        "electricity": {
            "previous": item(bill.electricity_previous_reading_id),
            "current": item(bill.electricity_current_reading_id),
        },
        "water": {
            "previous": item(bill.water_previous_reading_id),
            "current": item(bill.water_current_reading_id),
        },
    }


@router.get("/bills/{bill_id}/meter-evidence/{reading_id}/image")
def meter_evidence_image(
    bill_id: int, reading_id: int, db: DB, resident: Resident, storage: Storage
):
    reading = evidence_reading(db, owned_bill(db, bill_id, resident.id), reading_id)
    image = storage.read(reading.raw_image_key)
    if image is None:
        raise HTTPException(404, "Meter evidence image not found")
    return Response(
        image,
        media_type=reading.raw_image_content_type,
        headers={"Content-Disposition": 'inline; filename="meter-evidence"'},
    )
