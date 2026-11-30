"""Admin-controlled payment confirmation for immutable issued-bill amounts."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.admin import ActiveAdmin
from app.audit import audit
from app.db import get_db
from app.models import Bill, BillStatus, PaymentMethod, PaymentRecord, PaymentStatus

router = APIRouter(prefix="/admin", tags=["payments"])
DB = Annotated[Session, Depends(get_db)]


class MarkPaidRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    paid_at: datetime | None = None
    reference_note: str | None = Field(default=None, max_length=500)

    @field_validator("paid_at")
    @classmethod
    def timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("must include a timezone")
        return value


def payment_data(payment: PaymentRecord, bill: Bill | None = None) -> dict:
    result = {
        "id": payment.id,
        "bill_id": payment.bill_id,
        "amount": str(payment.amount),
        "status": payment.status.value,
        "method": payment.method.value,
        "paid_at": payment.paid_at,
        "confirmed_at": payment.confirmed_at,
        "confirmed_by": payment.confirmed_by,
        "reference_note": payment.reference_note,
    }
    if bill is not None:
        result["room_number"] = bill.room_number_snapshot
    return result


def ensure_payment(db: Session, bill: Bill) -> PaymentRecord:
    payment = db.scalar(select(PaymentRecord).where(PaymentRecord.bill_id == bill.id))
    if payment is None:
        if bill.status != BillStatus.ISSUED or bill.total_amount is None:
            raise ValueError("Only issued bills with a finalized total can have payments")
        payment = PaymentRecord(
            bill_id=bill.id,
            amount=bill.total_amount,
            status=PaymentStatus.UNPAID,
            method=PaymentMethod.PROMPTPAY,
        )
        db.add(payment)
        db.flush()
    return payment


@router.get("/payments")
def list_payments(db: DB, _: ActiveAdmin, billing_cycle_id: int | None = None):
    query = select(PaymentRecord, Bill).join(Bill)
    if billing_cycle_id is not None:
        query = query.where(Bill.billing_cycle_id == billing_cycle_id)
    return [
        payment_data(payment, bill)
        for payment, bill in db.execute(query.order_by(PaymentRecord.id))
    ]


@router.post("/bills/{bill_id}/mark-paid")
def mark_paid(bill_id: int, db: DB, admin: ActiveAdmin, body: MarkPaidRequest = MarkPaidRequest()):
    bill = db.get(Bill, bill_id)
    if bill is None or bill.status != BillStatus.ISSUED or bill.total_amount is None:
        raise HTTPException(409, "Only finalized issued bills can be marked paid")
    payment = ensure_payment(db, bill)
    if payment.status == PaymentStatus.PAID:
        return payment_data(payment, bill)
    now = datetime.now(UTC)
    payment.status = PaymentStatus.PAID
    payment.paid_at = body.paid_at or now
    payment.confirmed_at = now
    payment.confirmed_by = admin.id
    payment.reference_note = body.reference_note
    audit(db, admin, "payment_marked_paid", resident_id=bill.resident_id, room_id=bill.room_id)
    db.commit()
    db.refresh(payment)
    return payment_data(payment, bill)
