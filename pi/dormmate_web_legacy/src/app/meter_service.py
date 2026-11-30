from datetime import UTC, datetime

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.audit import audit
from app.models import Meter, MeterReading, ReadingSource, User, VerificationStatus
from app.storage import MeterImageStorage


async def create_meter_reading(
    db: Session,
    storage: MeterImageStorage,
    meter: Meter,
    upload: UploadFile,
    captured_at: datetime | None,
    source: ReadingSource,
    actor: User,
) -> MeterReading:
    """Create a reading usable by manual and future robot ingestion endpoints."""
    stored = await storage.save(upload)
    try:
        reading = MeterReading(
            meter_id=meter.id,
            captured_at=captured_at or datetime.now(UTC),
            source=source,
            raw_image_key=stored.key,
            raw_image_content_type=stored.content_type,
            verification_status=VerificationStatus.PENDING,
        )
        db.add(reading)
        audit(db, actor, "meter_reading_uploaded", room_id=meter.room_id)
        db.commit()
        db.refresh(reading)
        return reading
    except Exception:
        db.rollback()
        storage.delete(stored.key)
        raise
