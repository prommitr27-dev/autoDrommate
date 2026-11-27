from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.line_messaging import LineMessagingClient
from app.models import Bill, BillStatus, NotificationDelivery, NotificationStatus, User


def money(value):
    return f"฿{value:,.2f}"


def bill_ready_message(bill: Bill) -> dict:
    from app.core.config import get_settings

    month = bill.billing_cycle.period_start.strftime("%B %Y")
    url = get_settings().line_mini_app_liff_url + f"/resident/bills/{bill.id}"
    total = money(bill.total_amount)
    return {
        "type": "flex",
        "altText": f"Your {month} dormitory bill is ready. Total {total}.",
        "contents": {
            "type": "bubble",
            "body": {
                "type": "box",
                "layout": "vertical",
                "contents": [
                    {"type": "text", "text": "DormMate", "weight": "bold"},
                    {"type": "text", "text": f"{month} bill is ready", "weight": "bold"},
                    {"type": "text", "text": f"Room {bill.room_number_snapshot}"},
                    {
                        "type": "text",
                        "text": f"Electricity {bill.electricity_usage} units · {money(bill.electricity_amount)}",
                    },
                    {
                        "type": "text",
                        "text": f"Water {bill.water_usage} units · {money(bill.water_amount)}",
                    },
                    {"type": "text", "text": f"Room rent {money(bill.room_rent)}"},
                    {"type": "text", "text": f"Fixed fees {money(bill.fixed_fees)}"},
                    {"type": "text", "text": f"Total {total}", "weight": "bold"},
                ],
            },
            "footer": {
                "type": "box",
                "layout": "vertical",
                "contents": [
                    {
                        "type": "button",
                        "action": {"type": "uri", "label": "View My Bill", "uri": url},
                    }
                ],
            },
        },
    }


def create_deliveries(db: Session, bills: list[Bill]):
    for bill in bills:
        if (
            db.scalar(
                select(NotificationDelivery.id).where(
                    NotificationDelivery.bill_id == bill.id, NotificationDelivery.channel == "line"
                )
            )
            is None
        ):
            db.add(
                NotificationDelivery(
                    bill_id=bill.id,
                    resident_id=bill.resident_id,
                    channel="line",
                    status=NotificationStatus.PENDING,
                )
            )


def dispatch(db: Session, delivery: NotificationDelivery, client: LineMessagingClient):
    if delivery.status == NotificationStatus.SENT:
        return delivery
    bill = db.get(Bill, delivery.bill_id)
    resident = db.get(User, delivery.resident_id)
    delivery.attempt_count += 1
    delivery.attempted_at = datetime.now(UTC)
    if (
        bill is None
        or bill.status != BillStatus.ISSUED
        or resident is None
        or not resident.is_active
        or not resident.line_user_id
    ):
        delivery.status = NotificationStatus.SKIPPED
        delivery.safe_failure_message = "Resident has not connected LINE."
        db.commit()
        return delivery
    ok, code, message = client.send_bill_ready(resident.line_user_id, bill_ready_message(bill))
    if ok:
        delivery.status = NotificationStatus.SENT
        delivery.sent_at = delivery.sent_at or datetime.now(UTC)
        delivery.failure_code = delivery.safe_failure_message = None
    else:
        delivery.status = NotificationStatus.FAILED
        delivery.failure_code = code
        delivery.safe_failure_message = message or "LINE notification could not be delivered."
    db.commit()
    return delivery


def resend(
    db: Session, delivery: NotificationDelivery, client: LineMessagingClient
) -> tuple[bool, str | None]:
    """Send an additional message without changing the original successful delivery."""
    bill = db.get(Bill, delivery.bill_id)
    resident = db.get(User, delivery.resident_id)
    delivery.attempt_count += 1
    delivery.resend_count += 1
    delivery.attempted_at = datetime.now(UTC)
    if (
        bill is None
        or bill.status != BillStatus.ISSUED
        or resident is None
        or not resident.is_active
        or not resident.line_user_id
    ):
        return False, "Resident has not connected LINE."
    ok, _, message = client.send_bill_ready(resident.line_user_id, bill_ready_message(bill))
    return ok, message or "LINE notification could not be delivered."
