from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.admin import ActiveAdmin, commit_or_conflict
from app.audit import audit
from app.billing_service import BillingGenerationError, finalize_cycle, generate_bills
from app.db import get_db
from app.line_messaging import get_line_messaging_client
from app.models import (
    Bill,
    BillingCycle,
    BillingCycleStatus,
    BillingRate,
    NotificationDelivery,
    NotificationStatus,
)
from app.notification_service import create_deliveries, dispatch, resend
from app.payments import ensure_payment

router = APIRouter(prefix="/admin", tags=["billing"])
DB = Annotated[Session, Depends(get_db)]


class BillingRateCreate(BaseModel):
    electricity_rate: Decimal = Field(ge=0, max_digits=14, decimal_places=4)
    water_rate: Decimal = Field(ge=0, max_digits=14, decimal_places=4)
    fixed_fees: Decimal = Field(default=Decimal("0"), ge=0, max_digits=14, decimal_places=2)
    effective_from: datetime
    effective_to: datetime | None = None

    @field_validator("effective_from", "effective_to")
    @classmethod
    def timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("must include a timezone")
        return value


class BillingCycleCreate(BaseModel):
    year: int = Field(ge=2000, le=9999)
    month: int = Field(ge=1, le=12)
    period_start: datetime
    period_end: datetime

    @field_validator("period_start", "period_end")
    @classmethod
    def timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("must include a timezone")
        return value


def rate_data(rate: BillingRate) -> dict:
    return {
        "id": rate.id,
        "electricity_rate": str(rate.electricity_rate),
        "water_rate": str(rate.water_rate),
        "fixed_fees": str(rate.fixed_fees),
        "effective_from": rate.effective_from,
        "effective_to": rate.effective_to,
        "created_at": rate.created_at,
    }


def cycle_data(cycle: BillingCycle, include_bills: bool = False) -> dict:
    result = {
        "id": cycle.id,
        "year": cycle.year,
        "month": cycle.month,
        "period_start": cycle.period_start,
        "period_end": cycle.period_end,
        "status": cycle.status.value,
        "created_at": cycle.created_at,
        "finalized_at": cycle.finalized_at,
        "finalized_by": cycle.finalized_by,
    }
    if include_bills:
        result["bills"] = [bill_data(bill) for bill in cycle.bills]
    return result


def bill_data(bill: Bill) -> dict:
    return {
        "id": bill.id,
        "billing_cycle_id": bill.billing_cycle_id,
        "room_id": bill.room_id,
        "resident_id": bill.resident_id,
        "room_number_snapshot": bill.room_number_snapshot,
        "resident_name_snapshot": bill.resident_name_snapshot,
        "electricity": {
            "previous": decimal_or_none(bill.electricity_previous),
            "current": decimal_or_none(bill.electricity_current),
            "usage": decimal_or_none(bill.electricity_usage),
            "rate": decimal_or_none(bill.electricity_rate),
            "amount": decimal_or_none(bill.electricity_amount),
        },
        "water": {
            "previous": decimal_or_none(bill.water_previous),
            "current": decimal_or_none(bill.water_current),
            "usage": decimal_or_none(bill.water_usage),
            "rate": decimal_or_none(bill.water_rate),
            "amount": decimal_or_none(bill.water_amount),
        },
        "room_rent": str(bill.room_rent),
        "fixed_fees": str(bill.fixed_fees),
        "total_amount": decimal_or_none(bill.total_amount),
        "status": bill.status.value,
        "calculation_status": bill.calculation_status.value,
        "created_at": bill.created_at,
        "finalized_at": bill.finalized_at,
        "issues": [
            {"code": issue.code, "message": issue.message, "is_blocking": issue.is_blocking}
            for issue in bill.issues
        ],
    }


def decimal_or_none(value: Decimal | None) -> str | None:
    return None if value is None else str(value)


def get_cycle_or_404(db: Session, cycle_id: int, lock: bool = False) -> BillingCycle:
    query = select(BillingCycle).where(BillingCycle.id == cycle_id)
    if lock:
        query = query.with_for_update()
    cycle = db.scalar(query)
    if cycle is None:
        raise HTTPException(404, "Billing cycle not found")
    return cycle


@router.get("/billing-rates")
def list_billing_rates(db: DB, _: ActiveAdmin):
    return [
        rate_data(rate)
        for rate in db.scalars(
            select(BillingRate).order_by(BillingRate.effective_from.desc(), BillingRate.id.desc())
        ).all()
    ]


@router.post("/billing-rates", status_code=status.HTTP_201_CREATED)
def create_billing_rate(body: BillingRateCreate, db: DB, admin: ActiveAdmin):
    if body.effective_to is not None and body.effective_to < body.effective_from:
        raise HTTPException(422, "effective_to must not be before effective_from")
    overlaps = db.scalar(
        select(BillingRate.id).where(
            BillingRate.effective_from <= (body.effective_to or datetime.max.replace(tzinfo=UTC)),
            or_(
                BillingRate.effective_to.is_(None), BillingRate.effective_to >= body.effective_from
            ),
        )
    )
    if overlaps is not None:
        raise HTTPException(409, "Billing rate effective period overlaps an existing rate")
    rate = BillingRate(**body.model_dump())
    db.add(rate)
    db.flush()
    audit(db, admin, "billing_rate_created")
    commit_or_conflict(db, "Billing rate effective period overlaps an existing rate")
    db.refresh(rate)
    return rate_data(rate)


@router.get("/billing-cycles")
def list_billing_cycles(db: DB, _: ActiveAdmin):
    cycles = db.scalars(
        select(BillingCycle).order_by(BillingCycle.year.desc(), BillingCycle.month.desc())
    ).all()
    return [cycle_data(cycle) for cycle in cycles]


@router.post("/billing-cycles", status_code=status.HTTP_201_CREATED)
def create_billing_cycle(body: BillingCycleCreate, db: DB, admin: ActiveAdmin):
    if body.period_end < body.period_start:
        raise HTTPException(422, "period_end must not be before period_start")
    cycle = BillingCycle(**body.model_dump(), status=BillingCycleStatus.DRAFT)
    db.add(cycle)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A billing cycle already exists for this year and month") from None
    audit(db, admin, "billing_cycle_created")
    db.commit()
    db.refresh(cycle)
    return cycle_data(cycle)


@router.get("/billing-cycles/{cycle_id}")
def get_billing_cycle(cycle_id: int, db: DB, _: ActiveAdmin):
    cycle = db.scalar(
        select(BillingCycle)
        .where(BillingCycle.id == cycle_id)
        .options(selectinload(BillingCycle.bills).selectinload(Bill.issues))
    )
    if cycle is None:
        raise HTTPException(404, "Billing cycle not found")
    return cycle_data(cycle, include_bills=True)


@router.post("/billing-cycles/{cycle_id}/generate")
def generate_billing_cycle(cycle_id: int, db: DB, admin: ActiveAdmin):
    cycle = get_cycle_or_404(db, cycle_id, lock=True)
    try:
        generate_bills(db, cycle)
    except BillingGenerationError as error:
        raise HTTPException(409, str(error)) from None
    audit(db, admin, "billing_cycle_generated")
    db.commit()
    cycle = db.scalar(
        select(BillingCycle)
        .where(BillingCycle.id == cycle_id)
        .options(selectinload(BillingCycle.bills).selectinload(Bill.issues))
    )
    return cycle_data(cycle, include_bills=True)


@router.post("/billing-cycles/{cycle_id}/finalize")
def finalize_billing_cycle(cycle_id: int, db: DB, admin: ActiveAdmin):
    cycle = get_cycle_or_404(db, cycle_id, lock=True)
    try:
        bills = finalize_cycle(db, cycle, admin, datetime.now(UTC))
        create_deliveries(db, bills)
        for bill in bills:
            ensure_payment(db, bill)
    except BillingGenerationError as error:
        raise HTTPException(409, str(error)) from None
    audit(db, admin, "billing_cycle_finalized")
    db.commit()
    # Delivery is intentionally after the durable finalization commit.
    client = get_line_messaging_client()
    for delivery in db.scalars(
        select(NotificationDelivery).where(
            NotificationDelivery.bill_id.in_([bill.id for bill in bills])
        )
    ).all():
        dispatch(db, delivery, client)
    return cycle_data(cycle)


@router.get("/notifications")
def list_notifications(
    db: DB,
    _: ActiveAdmin,
    billing_cycle_id: int | None = None,
    status: NotificationStatus | None = None,
):
    query = select(NotificationDelivery).join(Bill)
    if billing_cycle_id is not None:
        query = query.where(Bill.billing_cycle_id == billing_cycle_id)
    if status is not None:
        query = query.where(NotificationDelivery.status == status)
    return [
        {
            "id": item.id,
            "bill_id": item.bill_id,
            "resident_id": item.resident_id,
            "room_number": db.get(Bill, item.bill_id).room_number_snapshot,
            "status": item.status,
            "attempted_at": item.attempted_at,
            "sent_at": item.sent_at,
            "attempt_count": item.attempt_count,
            "resend_count": item.resend_count,
            "failure_message": item.safe_failure_message,
        }
        for item in db.scalars(query.order_by(NotificationDelivery.id)).all()
    ]


@router.post("/notifications/{notification_id}/retry")
def retry_notification(notification_id: int, db: DB, admin: ActiveAdmin):
    delivery = db.get(NotificationDelivery, notification_id)
    if delivery is None:
        raise HTTPException(404, "Notification not found")
    if delivery.status == NotificationStatus.SENT:
        raise HTTPException(409, "Notification was already sent")
    dispatch(db, delivery, get_line_messaging_client())
    audit(db, admin, "bill_notification_retried", resident_id=delivery.resident_id)
    db.commit()
    return {
        "id": delivery.id,
        "status": delivery.status,
        "failure_message": delivery.safe_failure_message,
    }


@router.post("/notifications/{notification_id}/resend")
def resend_notification(notification_id: int, db: DB, admin: ActiveAdmin):
    delivery = db.scalar(
        select(NotificationDelivery)
        .where(NotificationDelivery.id == notification_id)
        .with_for_update()
    )
    if delivery is None:
        raise HTTPException(404, "Notification not found")
    if delivery.status != NotificationStatus.SENT:
        raise HTTPException(409, "Only sent notifications can be resent")
    ok, message = resend(db, delivery, get_line_messaging_client())
    audit(db, admin, "bill_notification_resent", resident_id=delivery.resident_id)
    db.commit()
    if not ok:
        raise HTTPException(503, message)
    return {
        "id": delivery.id,
        "status": delivery.status,
        "attempted_at": delivery.attempted_at,
        "sent_at": delivery.sent_at,
        "attempt_count": delivery.attempt_count,
        "resend_count": delivery.resend_count,
    }


@router.get("/billing-cycles/{cycle_id}/bills")
def list_bills(cycle_id: int, db: DB, _: ActiveAdmin):
    get_cycle_or_404(db, cycle_id)
    bills = db.scalars(
        select(Bill)
        .where(Bill.billing_cycle_id == cycle_id)
        .order_by(Bill.room_number_snapshot)
        .options(selectinload(Bill.issues))
    ).all()
    return [bill_data(bill) for bill in bills]


@router.get("/bills/{bill_id}")
def get_bill(bill_id: int, db: DB, _: ActiveAdmin):
    bill = db.scalar(select(Bill).where(Bill.id == bill_id).options(selectinload(Bill.issues)))
    if bill is None:
        raise HTTPException(404, "Bill not found")
    return bill_data(bill)
