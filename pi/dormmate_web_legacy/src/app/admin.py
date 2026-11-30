from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, Field, SecretStr, field_validator
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.audit import audit
from app.auth import require_password_changed
from app.core.security import hash_password
from app.db import get_db
from app.models import Room, RoomAssignment, User, UserRole

router = APIRouter(prefix="/admin", tags=["administration"])
DB = Annotated[Session, Depends(get_db)]
Admin = Annotated[User, Depends(require_password_changed)]


def require_admin(user: Admin) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Administrator access required")
    return user


ActiveAdmin = Annotated[User, Depends(require_admin)]


class ResidentCreate(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    full_name: str = Field(min_length=1, max_length=200)
    temporary_password: SecretStr = Field(min_length=12, max_length=1024)

    @field_validator("username", "full_name")
    @classmethod
    def non_whitespace(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class ResidentUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=1, max_length=100)
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    is_active: bool | None = None

    @field_validator("username", "full_name")
    @classmethod
    def optional_non_whitespace(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class PasswordReset(BaseModel):
    temporary_password: SecretStr = Field(min_length=12, max_length=1024)


class RoomCreate(BaseModel):
    room_number: str = Field(min_length=1, max_length=50)
    floor: int = 1
    monthly_rent: Decimal = Field(default=Decimal("0"), ge=0, max_digits=14, decimal_places=2)

    @field_validator("room_number")
    @classmethod
    def valid_room_number(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class RoomUpdate(BaseModel):
    room_number: str | None = Field(default=None, min_length=1, max_length=50)
    floor: int | None = None
    is_active: bool | None = None
    monthly_rent: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)

    @field_validator("room_number")
    @classmethod
    def optional_room_number(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class MoveIn(BaseModel):
    room_id: int
    move_in_at: datetime | None = None

    @field_validator("move_in_at")
    @classmethod
    def timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("must include a timezone")
        return value


class MoveOut(BaseModel):
    move_out_at: datetime | None = None

    @field_validator("move_out_at")
    @classmethod
    def timezone_aware(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("must include a timezone")
        return value


def current_assignment(user: User) -> RoomAssignment | None:
    return next(
        (assignment for assignment in user.assignments if assignment.move_out_at is None), None
    )


def resident_data(resident: User, include_history: bool = False) -> dict:
    assignment = current_assignment(resident)
    result = {
        "id": resident.id,
        "username": resident.username,
        "full_name": resident.full_name,
        "is_active": resident.is_active,
        "must_change_password": resident.must_change_password,
        "line_linked": resident.line_user_id is not None,
        "current_room": None
        if assignment is None
        else {"id": assignment.room.id, "room_number": assignment.room.room_number},
        "move_in_at": None if assignment is None else assignment.move_in_at,
    }
    if include_history:
        result["assignment_history"] = [
            {
                "id": assignment.id,
                "room": {"id": assignment.room.id, "room_number": assignment.room.room_number},
                "move_in_at": assignment.move_in_at,
                "move_out_at": assignment.move_out_at,
            }
            for assignment in sorted(
                resident.assignments, key=lambda item: item.move_in_at, reverse=True
            )
        ]
    return result


def get_resident_or_404(db: Session, resident_id: int, lock: bool = False) -> User:
    statement = (
        select(User)
        .where(User.id == resident_id, User.role == UserRole.RESIDENT)
        .options(selectinload(User.assignments).selectinload(RoomAssignment.room))
    )
    if lock:
        statement = statement.with_for_update()
    resident = db.scalar(statement)
    if resident is None:
        raise HTTPException(404, "Resident not found")
    return resident


def get_room_or_404(db: Session, room_id: int, lock: bool = False) -> Room:
    statement = select(Room).where(Room.id == room_id)
    if lock:
        statement = statement.with_for_update()
    room = db.scalar(statement)
    if room is None:
        raise HTTPException(404, "Room not found")
    return room


def commit_or_conflict(db: Session, detail: str) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, detail) from None


def flush_or_conflict(db: Session, detail: str) -> None:
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, detail) from None


@router.get("/residents")
def list_residents(
    db: DB,
    _: ActiveAdmin,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 25,
):
    base = select(User).where(User.role == UserRole.RESIDENT)
    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    residents = db.scalars(
        base.order_by(User.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .options(selectinload(User.assignments).selectinload(RoomAssignment.room))
    ).all()
    return {
        "items": [resident_data(resident) for resident in residents],
        "page": page,
        "page_size": page_size,
        "total": total,
    }


@router.post("/residents", status_code=status.HTTP_201_CREATED)
def create_resident(body: ResidentCreate, db: DB, admin: ActiveAdmin):
    resident = User(
        username=body.username,
        full_name=body.full_name,
        password_hash=hash_password(body.temporary_password.get_secret_value()),
        role=UserRole.RESIDENT,
        is_active=True,
        must_change_password=True,
    )
    db.add(resident)
    flush_or_conflict(db, "Username already exists")
    audit(db, admin, "resident_created", resident_id=resident.id)
    commit_or_conflict(db, "Username already exists")
    db.refresh(resident)
    return resident_data(resident)


@router.get("/residents/{resident_id}")
def get_resident(resident_id: int, db: DB, _: ActiveAdmin):
    return resident_data(get_resident_or_404(db, resident_id), include_history=True)


@router.patch("/residents/{resident_id}")
def update_resident(resident_id: int, body: ResidentUpdate, db: DB, admin: ActiveAdmin):
    resident = get_resident_or_404(db, resident_id, lock=True)
    changes = body.model_dump(exclude_unset=True)
    if "is_active" in changes and changes["is_active"] is False and current_assignment(resident):
        raise HTTPException(409, "Move resident out before deactivation")
    for field, value in changes.items():
        setattr(resident, field, value)
    if changes:
        audit(db, admin, "resident_updated", resident_id=resident.id)
        commit_or_conflict(db, "Username already exists")
        db.refresh(resident)
    return resident_data(resident)


@router.post("/residents/{resident_id}/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(resident_id: int, body: PasswordReset, db: DB, admin: ActiveAdmin) -> Response:
    resident = get_resident_or_404(db, resident_id, lock=True)
    resident.password_hash = hash_password(body.temporary_password.get_secret_value())
    resident.must_change_password = True
    audit(db, admin, "resident_password_reset", resident_id=resident.id)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/residents/{resident_id}/deactivate", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_resident(resident_id: int, db: DB, admin: ActiveAdmin) -> Response:
    resident = get_resident_or_404(db, resident_id, lock=True)
    if current_assignment(resident):
        raise HTTPException(409, "Move resident out before deactivation")
    resident.is_active = False
    audit(db, admin, "resident_deactivated", resident_id=resident.id)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/residents/{resident_id}/line", status_code=status.HTTP_204_NO_CONTENT)
def unlink_resident_line(resident_id: int, db: DB, admin: ActiveAdmin) -> Response:
    resident = get_resident_or_404(db, resident_id, lock=True)
    if resident.line_user_id is not None:
        resident.line_user_id = None
        audit(db, admin, "resident_line_unlinked_by_admin", resident_id=resident.id)
        db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/rooms")
def list_rooms(db: DB, _: ActiveAdmin):
    rooms = db.scalars(select(Room).order_by(Room.floor, Room.room_number)).all()
    assignments = db.scalars(
        select(RoomAssignment)
        .where(RoomAssignment.move_out_at.is_(None))
        .options(selectinload(RoomAssignment.resident))
    ).all()
    by_room = {assignment.room_id: assignment for assignment in assignments}
    return [
        {
            "id": room.id,
            "room_number": room.room_number,
            "floor": room.floor,
            "is_active": room.is_active,
            "monthly_rent": str(room.monthly_rent),
            "occupancy_status": "occupied" if room.id in by_room else "vacant",
            "current_resident": None
            if room.id not in by_room
            else {
                "id": by_room[room.id].resident.id,
                "username": by_room[room.id].resident.username,
                "full_name": by_room[room.id].resident.full_name,
            },
        }
        for room in rooms
    ]


@router.post("/rooms", status_code=status.HTTP_201_CREATED)
def create_room(body: RoomCreate, db: DB, admin: ActiveAdmin):
    room = Room(**body.model_dump(), is_active=True)
    db.add(room)
    flush_or_conflict(db, "Room number already exists")
    audit(db, admin, "room_created", room_id=room.id)
    commit_or_conflict(db, "Room number already exists")
    db.refresh(room)
    return {
        "id": room.id,
        "room_number": room.room_number,
        "floor": room.floor,
        "is_active": room.is_active,
        "monthly_rent": str(room.monthly_rent),
    }


@router.patch("/rooms/{room_id}")
def update_room(room_id: int, body: RoomUpdate, db: DB, admin: ActiveAdmin):
    room = get_room_or_404(db, room_id, lock=True)
    changes = body.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(room, field, value)
    if changes:
        audit(db, admin, "room_updated", room_id=room.id)
        commit_or_conflict(db, "Room number already exists")
        db.refresh(room)
    return {
        "id": room.id,
        "room_number": room.room_number,
        "floor": room.floor,
        "is_active": room.is_active,
        "monthly_rent": str(room.monthly_rent),
    }


@router.post("/residents/{resident_id}/move-in", status_code=status.HTTP_201_CREATED)
def move_in(resident_id: int, body: MoveIn, db: DB, admin: ActiveAdmin):
    resident = get_resident_or_404(db, resident_id, lock=True)
    room = get_room_or_404(db, body.room_id, lock=True)
    if not resident.is_active:
        raise HTTPException(409, "Resident is inactive")
    if not room.is_active:
        raise HTTPException(409, "Room is inactive")
    if current_assignment(resident):
        raise HTTPException(409, "Resident already has a current room")
    occupied = db.scalar(
        select(RoomAssignment.id).where(
            RoomAssignment.room_id == room.id, RoomAssignment.move_out_at.is_(None)
        )
    )
    if occupied is not None:
        raise HTTPException(409, "Room is already occupied")
    assignment = RoomAssignment(
        room_id=room.id, resident_id=resident.id, move_in_at=body.move_in_at or datetime.now(UTC)
    )
    db.add(assignment)
    audit(db, admin, "resident_moved_in", resident_id=resident.id, room_id=room.id)
    commit_or_conflict(db, "Room is already occupied or resident is already assigned")
    db.refresh(assignment)
    return {
        "id": assignment.id,
        "room_id": assignment.room_id,
        "resident_id": assignment.resident_id,
        "move_in_at": assignment.move_in_at,
        "move_out_at": assignment.move_out_at,
    }


@router.post("/residents/{resident_id}/move-out", status_code=status.HTTP_200_OK)
def move_out(resident_id: int, body: MoveOut, db: DB, admin: ActiveAdmin):
    resident = get_resident_or_404(db, resident_id, lock=True)
    assignment = current_assignment(resident)
    if assignment is None:
        raise HTTPException(409, "Resident has no current room")
    moved_out_at = body.move_out_at or datetime.now(UTC)
    if moved_out_at < assignment.move_in_at:
        raise HTTPException(422, "move_out_at must not be before move_in_at")
    assignment.move_out_at = moved_out_at
    audit(db, admin, "resident_moved_out", resident_id=resident.id, room_id=assignment.room_id)
    db.commit()
    db.refresh(assignment)
    return {
        "id": assignment.id,
        "room_id": assignment.room_id,
        "resident_id": assignment.resident_id,
        "move_in_at": assignment.move_in_at,
        "move_out_at": assignment.move_out_at,
    }
