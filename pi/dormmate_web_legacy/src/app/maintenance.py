"""Private, resident-owned maintenance request workflow."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.admin import ActiveAdmin
from app.audit import audit
from app.db import get_db
from app.models import MaintenanceCategory, MaintenanceRequest, MaintenanceStatus
from app.resident import Resident, current_assignment
from app.storage import MeterImageStorage, get_meter_image_storage

router = APIRouter(tags=["maintenance"])
DB = Annotated[Session, Depends(get_db)]
Storage = Annotated[MeterImageStorage, Depends(get_meter_image_storage)]


class MaintenanceUpdate(BaseModel):
    status: MaintenanceStatus
    admin_note: str | None = Field(default=None, max_length=2000)

    @field_validator("admin_note")
    @classmethod
    def clean_note(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


def request_or_404(db: Session, request_id: int) -> MaintenanceRequest:
    request = db.scalar(
        select(MaintenanceRequest)
        .where(MaintenanceRequest.id == request_id)
        .options(joinedload(MaintenanceRequest.room), joinedload(MaintenanceRequest.resident))
    )
    if request is None:
        raise HTTPException(404, "Maintenance request not found")
    return request


def payload(request: MaintenanceRequest, image_path: str | None) -> dict:
    return {
        "id": request.id,
        "room_id": request.room_id,
        "room_number": request.room.room_number,
        "resident_id": request.resident_id,
        "resident_name": request.resident.full_name,
        "category": request.category.value,
        "title": request.title,
        "description": request.description,
        "status": request.status.value,
        "admin_note": request.admin_note,
        "created_at": request.created_at,
        "updated_at": request.updated_at,
        "resolved_at": request.resolved_at,
        "image_url": image_path if request.image_key else None,
    }


@router.post("/resident/maintenance", status_code=status.HTTP_201_CREATED)
async def create_request(
    db: DB,
    resident: Resident,
    storage: Storage,
    category: Annotated[MaintenanceCategory, Form()],
    title: Annotated[str, Form(min_length=1, max_length=200)],
    description: Annotated[str, Form(min_length=1, max_length=4000)],
    image: Annotated[UploadFile | None, File()] = None,
):
    assignment = current_assignment(db, resident.id)
    if assignment is None:
        raise HTTPException(
            409, "A current room assignment is required to create a maintenance request"
        )
    title, description = title.strip(), description.strip()
    if not title or not description:
        raise HTTPException(422, "Title and description must not be blank")
    stored = await storage.save(image) if image else None
    request = MaintenanceRequest(
        room_id=assignment.room_id,
        resident_id=resident.id,
        category=category,
        title=title,
        description=description,
        image_key=None if stored is None else stored.key,
        image_content_type=None if stored is None else stored.content_type,
    )
    db.add(request)
    db.commit()
    request = request_or_404(db, request.id)
    return payload(request, f"/resident/maintenance/{request.id}/image")


@router.get("/resident/maintenance")
def resident_requests(db: DB, resident: Resident):
    requests = (
        db.scalars(
            select(MaintenanceRequest)
            .where(MaintenanceRequest.resident_id == resident.id)
            .options(joinedload(MaintenanceRequest.room), joinedload(MaintenanceRequest.resident))
            .order_by(MaintenanceRequest.created_at.desc(), MaintenanceRequest.id.desc())
        )
        .unique()
        .all()
    )
    return [payload(request, f"/resident/maintenance/{request.id}/image") for request in requests]


@router.get("/resident/maintenance/{request_id}")
def resident_request(request_id: int, db: DB, resident: Resident):
    request = request_or_404(db, request_id)
    if request.resident_id != resident.id:
        raise HTTPException(404, "Maintenance request not found")
    return payload(request, f"/resident/maintenance/{request.id}/image")


@router.get("/resident/maintenance/{request_id}/image")
def resident_request_image(request_id: int, db: DB, resident: Resident, storage: Storage):
    request = request_or_404(db, request_id)
    if request.resident_id != resident.id or not request.image_key:
        raise HTTPException(404, "Maintenance request image not found")
    content = storage.read(request.image_key)
    if content is None:
        raise HTTPException(404, "Maintenance request image not found")
    return Response(content, media_type=request.image_content_type or "application/octet-stream")


@router.get("/admin/maintenance")
def admin_requests(
    db: DB,
    admin: ActiveAdmin,
    status_filter: MaintenanceStatus | None = Query(default=None, alias="status"),
):
    del admin
    query = select(MaintenanceRequest).options(
        joinedload(MaintenanceRequest.room), joinedload(MaintenanceRequest.resident)
    )
    if status_filter is not None:
        query = query.where(MaintenanceRequest.status == status_filter)
    requests = (
        db.scalars(
            query.order_by(MaintenanceRequest.created_at.desc(), MaintenanceRequest.id.desc())
        )
        .unique()
        .all()
    )
    return [payload(request, f"/admin/maintenance/{request.id}/image") for request in requests]


@router.get("/admin/maintenance/{request_id}")
def admin_request(request_id: int, db: DB, admin: ActiveAdmin):
    del admin
    request = request_or_404(db, request_id)
    return payload(request, f"/admin/maintenance/{request.id}/image")


@router.get("/admin/maintenance/{request_id}/image")
def admin_request_image(request_id: int, db: DB, admin: ActiveAdmin, storage: Storage):
    del admin
    request = request_or_404(db, request_id)
    if not request.image_key:
        raise HTTPException(404, "Maintenance request image not found")
    content = storage.read(request.image_key)
    if content is None:
        raise HTTPException(404, "Maintenance request image not found")
    return Response(content, media_type=request.image_content_type or "application/octet-stream")


@router.patch("/admin/maintenance/{request_id}")
def update_request(request_id: int, update: MaintenanceUpdate, db: DB, admin: ActiveAdmin):
    request = request_or_404(db, request_id)
    allowed = {
        MaintenanceStatus.OPEN: {MaintenanceStatus.IN_PROGRESS, MaintenanceStatus.CANCELLED},
        MaintenanceStatus.IN_PROGRESS: {MaintenanceStatus.RESOLVED, MaintenanceStatus.CANCELLED},
    }
    if update.status != request.status:
        if update.status not in allowed.get(request.status, set()):
            raise HTTPException(409, "Invalid maintenance request status transition")
        request.status = update.status
        if update.status == MaintenanceStatus.RESOLVED:
            request.resolved_at = datetime.now(UTC)
        audit(
            db,
            admin,
            "maintenance_request_status_updated",
            resident_id=request.resident_id,
            room_id=request.room_id,
        )
    request.admin_note = update.admin_note
    db.commit()
    request = request_or_404(db, request_id)
    return payload(request, f"/admin/maintenance/{request.id}/image")
