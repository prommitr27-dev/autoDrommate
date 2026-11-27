from sqlalchemy.orm import Session

from app.audit import audit
from app.models import MeterReading, OcrProcessingStatus, OcrSource, ReadingSource, User
from app.ocr import MeterReader
from app.storage import MeterImageStorage


def process_meter_reading(
    db: Session, storage: MeterImageStorage, reader: MeterReader, reading: MeterReading, actor: User
) -> MeterReading:
    """Retry-safe synchronous OCR; a future queue can call this same service."""
    reading.ocr_processing_status = OcrProcessingStatus.PROCESSING
    reading.ocr_error = None
    db.commit()
    raw_image = storage.read(reading.raw_image_key)
    if raw_image is None:
        reading.ocr_processing_status = OcrProcessingStatus.FAILED
        reading.ocr_error = "Raw image is unavailable"
        db.commit()
        return reading
    result = reader.read(raw_image, reading.meter.type, {"meter_id": str(reading.meter_id)})
    new_crop_key: str | None = None
    try:
        if result.cropped_image is not None and result.cropped_image_content_type is not None:
            stored_crop = storage.save_generated(
                result.cropped_image, result.cropped_image_content_type
            )
            new_crop_key = stored_crop.key
            old_crop_key = reading.cropped_image_key
            reading.cropped_image_key = stored_crop.key
            reading.cropped_image_content_type = stored_crop.content_type
            if old_crop_key:
                storage.delete(old_crop_key)
        reading.ocr_engine = result.engine
        if reading.source == ReadingSource.ROBOT:
            # Keep the Pi candidate immutable while exposing this independent server candidate.
            reading.server_ocr_value = result.value
        else:
            reading.ocr_value = result.value
            reading.ocr_confidence = result.confidence
            reading.ocr_source = OcrSource.SERVER
        reading.ocr_error = result.error_reason
        reading.ocr_processing_status = (
            OcrProcessingStatus.SUCCEEDED
            if result.error_reason is None and result.value is not None
            else OcrProcessingStatus.FAILED
        )
        audit(db, actor, "meter_reading_ocr_processed", room_id=reading.meter.room_id)
        db.commit()
    except Exception:
        db.rollback()
        if new_crop_key:
            storage.delete(new_crop_key)
        raise
    db.refresh(reading)
    return reading
