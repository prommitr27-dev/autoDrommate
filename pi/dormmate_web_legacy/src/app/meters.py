from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.admin import ActiveAdmin, commit_or_conflict
from app.audit import audit
from app.core.config import get_settings
from app.db import get_db
from app.meter_service import create_meter_reading
from app.models import (
    Meter,
    MeterReading,
    MeterType,
    OcrProcessingStatus,
    OcrSource,
    ReadingSource,
    Room,
    VerificationStatus,
)
from app.ocr import MeterReader, TesseractMeterReader, UnavailableMeterReader
from app.ocr_service import process_meter_reading
from app.storage import MeterImageStorage, get_meter_image_storage

router = APIRouter(prefix="/admin", tags=["meters"])
DB = Annotated[Session, Depends(get_db)]
Storage = Annotated[MeterImageStorage, Depends(get_meter_image_storage)]


def get_meter_reader() -> MeterReader:
    engine = get_settings().meter_ocr_engine.lower()
    if engine == "tesseract":
        return TesseractMeterReader()
    return UnavailableMeterReader(f"OCR engine '{engine}' is not configured")


Reader = Annotated[MeterReader, Depends(get_meter_reader)]


class MeterCreate(BaseModel):
    room_id: int
    type: MeterType
    serial_number: str | None = Field(default=None, max_length=100)
    installed_at: datetime | None = None

    @field_validator("serial_number")
    @classmethod
    def trim_serial(cls, value: str | None) -> str | None:
        return value.strip() or None if value else None


class MeterUpdate(BaseModel):
    serial_number: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None
    retired_at: datetime | None = None

    @field_validator("serial_number")
    @classmethod
    def trim_serial(cls, value: str | None) -> str | None:
        return value.strip() or None if value else None


class ReadingVerification(BaseModel):
    value: Decimal = Field(ge=0, max_digits=14, decimal_places=3)


def get_meter_or_404(db: Session, meter_id: int, lock: bool = False) -> Meter:
    statement = select(Meter).where(Meter.id == meter_id).options(selectinload(Meter.room))
    if lock:
        statement = statement.with_for_update()
    meter = db.scalar(statement)
    if meter is None:
        raise HTTPException(404, "Meter not found")
    return meter


def get_reading_or_404(db: Session, reading_id: int, lock: bool = False) -> MeterReading:
    statement = (
        select(MeterReading)
        .where(MeterReading.id == reading_id)
        .options(selectinload(MeterReading.meter).selectinload(Meter.room))
    )
    if lock:
        statement = statement.with_for_update()
    reading = db.scalar(statement)
    if reading is None:
        raise HTTPException(404, "Meter reading not found")
    return reading


def meter_data(meter: Meter, include_readings: bool = False) -> dict:
    result = {
        "id": meter.id,
        "room": {
            "id": meter.room.id,
            "room_number": meter.room.room_number,
            "floor": meter.room.floor,
        },
        "type": meter.type,
        "serial_number": meter.serial_number,
        "is_active": meter.is_active,
        "installed_at": meter.installed_at,
        "retired_at": meter.retired_at,
        "created_at": meter.created_at,
        "updated_at": meter.updated_at,
    }
    if include_readings:
        result["recent_readings"] = [reading_data(reading) for reading in meter.readings[:10]]
    return result


def reading_data(reading: MeterReading, storage: MeterImageStorage | None = None) -> dict:
    image_available = True if storage is None else storage.exists(reading.raw_image_key)
    return {
        "id": reading.id,
        "meter": {
            "id": reading.meter.id,
            "type": reading.meter.type,
            "serial_number": reading.meter.serial_number,
        },
        "room": {"id": reading.meter.room.id, "room_number": reading.meter.room.room_number},
        "captured_at": reading.captured_at,
        "source": reading.source,
        "verification_status": reading.verification_status,
        # Strings preserve exact NUMERIC values across JSON; clients must not use binary floats for billing.
        "ocr_value": None if reading.ocr_value is None else str(reading.ocr_value),
        "ocr_confidence": None if reading.ocr_confidence is None else str(reading.ocr_confidence),
        "ocr_processing_status": reading.ocr_processing_status,
        "ocr_engine": reading.ocr_engine,
        "ocr_source": reading.ocr_source,
        "pi_ocr_value": (
            str(reading.ocr_value)
            if reading.ocr_source == OcrSource.PI and reading.ocr_value is not None
            else None
        ),
        "pi_ocr_confidence": (
            str(reading.ocr_confidence)
            if reading.ocr_source == OcrSource.PI and reading.ocr_confidence is not None
            else None
        ),
        "server_ocr_value": (
            None if reading.server_ocr_value is None else str(reading.server_ocr_value)
        ),
        "ocr_error": reading.ocr_error,
        "verified_value": None if reading.verified_value is None else str(reading.verified_value),
        "verified_at": reading.verified_at,
        "raw_image_available": image_available,
        "raw_image_url": f"/admin/meter-readings/{reading.id}/image/raw"
        if image_available
        else None,
        "cropped_image_url": f"/admin/meter-readings/{reading.id}/image/crop"
        if reading.cropped_image_key
        else None,
        "created_at": reading.created_at,
        "updated_at": reading.updated_at,
    }


@router.get("/meters")
def list_meters(
    db: DB,
    _: ActiveAdmin,
    room_id: int | None = None,
    type: MeterType | None = None,
    is_active: bool | None = None,
):
    statement = select(Meter).options(
        selectinload(Meter.room), selectinload(Meter.readings).selectinload(MeterReading.meter)
    )
    if room_id is not None:
        statement = statement.where(Meter.room_id == room_id)
    if type is not None:
        statement = statement.where(Meter.type == type)
    if is_active is not None:
        statement = statement.where(Meter.is_active == is_active)
    return [
        meter_data(meter, include_readings=True)
        for meter in db.scalars(statement.order_by(Meter.room_id, Meter.type, Meter.id)).all()
    ]


@router.post("/meters", status_code=status.HTTP_201_CREATED)
def create_meter(body: MeterCreate, db: DB, admin: ActiveAdmin):
    room = db.get(Room, body.room_id)
    if room is None:
        raise HTTPException(404, "Room not found")
    if not room.is_active:
        raise HTTPException(409, "Room is inactive")
    meter = Meter(
        room_id=room.id,
        type=body.type,
        serial_number=body.serial_number,
        installed_at=body.installed_at,
        is_active=True,
    )
    db.add(meter)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "An active meter of this type already exists for this room"
        ) from None
    audit(db, admin, "meter_created", room_id=room.id)
    commit_or_conflict(db, "An active meter of this type already exists for this room")
    db.refresh(meter)
    meter.room = room
    return meter_data(meter)


@router.get("/meters/{meter_id}")
def get_meter(meter_id: int, db: DB, _: ActiveAdmin):
    meter = get_meter_or_404(db, meter_id)
    meter.readings = db.scalars(
        select(MeterReading)
        .where(MeterReading.meter_id == meter.id)
        .order_by(MeterReading.captured_at.desc())
        .limit(10)
        .options(selectinload(MeterReading.meter).selectinload(Meter.room))
    ).all()
    return meter_data(meter, include_readings=True)


@router.patch("/meters/{meter_id}")
def update_meter(meter_id: int, body: MeterUpdate, db: DB, admin: ActiveAdmin):
    meter = get_meter_or_404(db, meter_id, lock=True)
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        return meter_data(meter)
    desired_active = changes.get("is_active", meter.is_active)
    if desired_active and not meter.is_active:
        duplicate = db.scalar(
            select(Meter.id).where(
                Meter.room_id == meter.room_id,
                Meter.type == meter.type,
                Meter.is_active,
                Meter.id != meter.id,
            )
        )
        if duplicate:
            raise HTTPException(409, "An active meter of this type already exists for this room")
        meter.is_active = True
        meter.retired_at = None
    if changes.get("is_active") is False:
        meter.is_active = False
        meter.retired_at = changes.get("retired_at") or datetime.now(UTC)
    elif "retired_at" in changes:
        if changes["retired_at"] is not None:
            meter.is_active = False
        meter.retired_at = changes["retired_at"]
    if "serial_number" in changes:
        meter.serial_number = changes["serial_number"]
    audit(
        db,
        admin,
        "meter_retired" if not meter.is_active else "meter_updated",
        room_id=meter.room_id,
    )
    commit_or_conflict(db, "An active meter of this type already exists for this room")
    db.refresh(meter)
    return meter_data(meter)


@router.post("/meters/{meter_id}/readings", status_code=status.HTTP_201_CREATED)
async def upload_reading(
    meter_id: int,
    db: DB,
    admin: ActiveAdmin,
    storage: Storage,
    image: Annotated[UploadFile, File()],
    captured_at: Annotated[datetime | None, Form()] = None,
):
    meter = get_meter_or_404(db, meter_id)
    if not meter.is_active:
        raise HTTPException(409, "Meter is retired")
    if captured_at is not None and (captured_at.tzinfo is None or captured_at.utcoffset() is None):
        raise HTTPException(422, "captured_at must include a timezone")
    reading = await create_meter_reading(
        db, storage, meter, image, captured_at, ReadingSource.MANUAL, admin
    )
    reading.meter = meter
    return reading_data(reading, storage)


@router.get("/meter-readings")
def list_readings(
    db: DB,
    _: ActiveAdmin,
    storage: Storage,
    room_id: int | None = None,
    meter_id: int | None = None,
    meter_type: MeterType | None = None,
    verification_status: VerificationStatus | None = None,
    captured_from: datetime | None = None,
    captured_to: datetime | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 25,
):
    statement = (
        select(MeterReading)
        .join(Meter)
        .options(selectinload(MeterReading.meter).selectinload(Meter.room))
    )
    if room_id is not None:
        statement = statement.where(Meter.room_id == room_id)
    if meter_id is not None:
        statement = statement.where(MeterReading.meter_id == meter_id)
    if meter_type is not None:
        statement = statement.where(Meter.type == meter_type)
    if verification_status is not None:
        statement = statement.where(MeterReading.verification_status == verification_status)
    if captured_from is not None:
        statement = statement.where(MeterReading.captured_at >= captured_from)
    if captured_to is not None:
        statement = statement.where(MeterReading.captured_at <= captured_to)
    total = db.scalar(select(func.count()).select_from(statement.order_by(None).subquery())) or 0
    readings = db.scalars(
        statement.order_by(MeterReading.captured_at.desc(), MeterReading.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return {
        "items": [reading_data(reading, storage) for reading in readings],
        "page": page,
        "page_size": page_size,
        "total": total,
    }


@router.get("/meter-readings/{reading_id:int}")
def get_reading(reading_id: int, db: DB, _: ActiveAdmin, storage: Storage):
    return reading_data(get_reading_or_404(db, reading_id), storage)


@router.get("/meter-readings/{reading_id:int}/image/raw")
def raw_image(reading_id: int, db: DB, _: ActiveAdmin, storage: Storage):
    reading = get_reading_or_404(db, reading_id)
    image = storage.read(reading.raw_image_key)
    if image is None:
        raise HTTPException(404, "Image not found")
    return Response(
        image,
        media_type=reading.raw_image_content_type,
        headers={"Content-Disposition": f'inline; filename="meter-reading-{reading.id}"'},
    )


@router.get("/meter-readings/{reading_id:int}/image/crop")
def cropped_image(reading_id: int, db: DB, _: ActiveAdmin, storage: Storage):
    reading = get_reading_or_404(db, reading_id)
    if reading.cropped_image_key is None or reading.cropped_image_content_type is None:
        raise HTTPException(404, "Cropped image not found")
    image = storage.read(reading.cropped_image_key)
    if image is None:
        raise HTTPException(404, "Cropped image not found")
    return Response(
        image,
        media_type=reading.cropped_image_content_type,
        headers={"Content-Disposition": f'inline; filename="meter-reading-{reading.id}-crop"'},
    )


@router.post("/meter-readings/{reading_id:int}/process-ocr")
def process_ocr(reading_id: int, db: DB, admin: ActiveAdmin, storage: Storage, reader: Reader):
    reading = get_reading_or_404(db, reading_id, lock=True)
    processed = process_meter_reading(db, storage, reader, reading, admin)
    return reading_data(processed, storage)


@router.post("/meter-readings/{reading_id:int}/verify")
def verify_reading(reading_id: int, body: ReadingVerification, db: DB, admin: ActiveAdmin):
    reading = get_reading_or_404(db, reading_id, lock=True)
    reading.verified_value = body.value
    reading.verification_status = (
        VerificationStatus.APPROVED
        if reading.ocr_value is None or reading.ocr_value == body.value
        else VerificationStatus.CORRECTED
    )
    reading.verified_by = admin.id
    reading.verified_at = datetime.now(UTC)
    audit(db, admin, "meter_reading_verified", room_id=reading.meter.room_id)
    db.commit()
    db.refresh(reading)
    return reading_data(reading)


@router.get("/meter-readings/ocr-stats")
def ocr_stats(db: DB, _: ActiveAdmin):
    readings = db.scalars(select(MeterReading)).all()
    processed = [
        reading
        for reading in readings
        if reading.ocr_processing_status != OcrProcessingStatus.NOT_PROCESSED
    ]
    succeeded = [
        reading
        for reading in processed
        if reading.ocr_processing_status == OcrProcessingStatus.SUCCEEDED
    ]
    failed = [
        reading
        for reading in processed
        if reading.ocr_processing_status == OcrProcessingStatus.FAILED
    ]
    comparable = [
        reading
        for reading in readings
        if reading.ocr_value is not None and reading.verified_value is not None
    ]
    exact_matches = [
        reading for reading in comparable if reading.ocr_value == reading.verified_value
    ]
    return {
        "total_processed": len(processed),
        "ocr_succeeded": len(succeeded),
        "ocr_failed": len(failed),
        "verified_comparable": len(comparable),
        "exact_matches": len(exact_matches),
        "corrections_required": sum(
            reading.verification_status == VerificationStatus.CORRECTED for reading in readings
        ),
        "accuracy_percentage": None
        if not comparable
        else str(
            (Decimal(len(exact_matches)) * Decimal("100") / Decimal(len(comparable))).quantize(
                Decimal("0.01")
            )
        ),
    }
