"""Phase-one robot relay: devices authenticate separately from human users."""

import secrets
from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    Header,
    HTTPException,
    Response,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.admin import ActiveAdmin
from app.audit import audit
from app.core.config import get_settings
from app.core.security import hash_password
from app.db import get_db
from app.meters import Reader
from app.models import (
    Meter,
    MeterReading,
    MeterType,
    OcrSource,
    ReadingSource,
    RobotCapture,
    RobotCaptureStatus,
    Room,
    User,
    UserRole,
    VerificationStatus,
)
from app.storage import MeterImageStorage, get_meter_image_storage

router = APIRouter(prefix="/robot", tags=["robot"])
DB = Annotated[Session, Depends(get_db)]
Storage = Annotated[MeterImageStorage, Depends(get_meter_image_storage)]

ESP32_COMMANDS = {
    "MOVE_FORWARD_START",
    "MOVE_FORWARD_STOP",
    "MOVE_BACKWARD_START",
    "MOVE_BACKWARD_STOP",
    "TURN_LEFT_START",
    "TURN_LEFT_STOP",
    "TURN_RIGHT_START",
    "TURN_RIGHT_STOP",
    "STOP",
    "COLLECTOR_ON",
    "COLLECTOR_OFF",
    "CAMERA_PAN_LEFT",
    "CAMERA_PAN_RIGHT",
    "CAMERA_TILT_UP",
    "CAMERA_TILT_DOWN",
}


class Command(BaseModel):
    command: str


class CaptureSubmit(BaseModel):
    room_number: str = Field(min_length=1, max_length=50)
    meter_type: MeterType


def pi_token(x_robot_token: Annotated[str | None, Header()] = None) -> None:
    expected = get_settings().robot_pi_token
    if expected is None or not x_robot_token or x_robot_token != expected.get_secret_value():
        raise HTTPException(401, "Invalid Pi device token")


ROBOT_DEVICE_USERNAME = "__system_robot_device__"


def robot_device_actor(db: Session) -> User:
    """Use a disabled service account because audit_logs requires an actor user."""
    actor = db.scalar(select(User).where(User.username == ROBOT_DEVICE_USERNAME))
    if actor is None:
        actor = User(
            username=ROBOT_DEVICE_USERNAME,
            full_name="DormMate Robot Device",
            password_hash=hash_password(secrets.token_urlsafe(32)),
            role=UserRole.ADMIN,
            is_active=False,
            must_change_password=False,
        )
        db.add(actor)
        db.flush()
    return actor


def capture_data(capture: RobotCapture) -> dict:
    return {
        "id": capture.id,
        "pi_ocr_value": None if capture.pi_ocr_value is None else str(capture.pi_ocr_value),
        "pi_ocr_confidence": None
        if capture.pi_ocr_confidence is None
        else str(capture.pi_ocr_confidence),
        "server_ocr_value": None
        if capture.server_ocr_value is None
        else str(capture.server_ocr_value),
        "captured_at": capture.captured_at,
        "received_at": capture.received_at,
        "status": capture.status.value,
        "image_url": f"/robot/captures/{capture.id}/image",
        "submitted_reading_id": capture.submitted_reading_id,
    }


class DeviceHub:
    def __init__(self):
        self.connections: dict[str, WebSocket] = {}
        self.last_seen: dict[str, datetime] = {}

    async def send(self, device: str, message: dict) -> None:
        socket = self.connections.get(device)
        if socket is None:
            raise HTTPException(409, f"{device} is offline")
        await socket.send_json(message)


hub = DeviceHub()


def status_data() -> dict:
    return {
        device: {"connected": device in hub.connections, "last_seen": hub.last_seen.get(device)}
        for device in ("esp32", "pi")
    }


@router.get("/status")
def robot_status(_: ActiveAdmin):
    return status_data()


# --- Automatic mission (proposal in pi/REQUESTS.md, to agree with Joo) ---------
# The Pi's mission state machine (doc 20 §4) pushes a snapshot here; the web only
# reads it and can ask the Pi to start or stop (doc 20 §10). Kept in memory: the
# robot sends a fresh snapshot every second or so, and a restart simply waits for
# the next one.

MissionState = Literal[
    "INIT",
    "READY",
    "PERIMETER",
    "METER_STOP",
    "SWEEP",
    "ROW_END",
    "OBSTACLE_WAIT",
    "STOPPED",
    "FAULT",
    "DONE",
]


class MissionMeter(BaseModel):
    index: int = Field(ge=1, le=6)
    kind: Literal["water", "electricity"]
    value: str | None = Field(default=None, max_length=12)
    capture_id: int | None = None


class MissionReport(BaseModel):
    state: MissionState
    current_meter: int | None = Field(default=None, ge=1, le=6)
    battery_v: float | None = Field(default=None, ge=0, le=20)
    fault: str | None = Field(default=None, max_length=200)
    meters: list[MissionMeter] = Field(default_factory=list, max_length=6)


class MissionStore:
    def __init__(self):
        self.report: MissionReport | None = None
        self.updated_at: datetime | None = None


mission = MissionStore()


def mission_data() -> dict:
    report = mission.report
    meters = []
    if report is not None:
        for meter in sorted(report.meters, key=lambda item: item.index):
            meters.append(
                {
                    "index": meter.index,
                    "kind": meter.kind,
                    "value": meter.value,
                    "image_url": None
                    if meter.capture_id is None
                    else f"/robot/captures/{meter.capture_id}/image",
                }
            )
    return {
        "state": None if report is None else report.state,
        "current_meter": None if report is None else report.current_meter,
        "battery_v": None if report is None else report.battery_v,
        "fault": None if report is None else report.fault,
        "meters": meters,
        "updated_at": mission.updated_at,
        "pi_connected": "pi" in hub.connections,
    }


@router.post("/device/pi/mission")
def pi_mission_report(body: MissionReport, _: Annotated[None, Depends(pi_token)]):
    now = datetime.now(UTC)
    mission.report = body
    mission.updated_at = now
    hub.last_seen["pi"] = now
    return {"accepted": True}


@router.get("/mission")
def mission_status(_: ActiveAdmin):
    return mission_data()


@router.post("/mission/start")
async def mission_start(_: ActiveAdmin):
    await hub.send("pi", {"type": "mission", "command": "START"})
    return {"accepted": True}


@router.post("/mission/stop")
async def mission_stop(_: ActiveAdmin):
    await hub.send("pi", {"type": "mission", "command": "STOP"})
    return {"accepted": True}


@router.post("/esp32/command")
async def esp32_command(body: Command, _: ActiveAdmin):
    if body.command not in ESP32_COMMANDS:
        raise HTTPException(422, "Unsupported ESP32 command")
    await hub.send("esp32", {"type": "command", "command": body.command, "timeout_ms": 750})
    return {"accepted": True}


@router.post("/pi/capture")
async def pi_capture(_: ActiveAdmin):
    await hub.send("pi", {"type": "command", "command": "CAPTURE_METER"})
    return {"accepted": True}


@router.post("/device/pi/captures", status_code=status.HTTP_201_CREATED)
async def pi_upload_capture(
    db: DB,
    storage: Storage,
    _: Annotated[None, Depends(pi_token)],
    image: Annotated[UploadFile, File()],
    pi_ocr_value: Annotated[Decimal | None, Form()] = None,
    pi_ocr_confidence: Annotated[Decimal | None, Form()] = None,
    captured_at: Annotated[datetime | None, Form()] = None,
):
    if pi_ocr_confidence is not None and not Decimal("0") <= pi_ocr_confidence <= Decimal("1"):
        raise HTTPException(422, "pi_ocr_confidence must be between 0 and 1")
    stored = await storage.save(image)
    capture = RobotCapture(
        image_key=stored.key,
        image_content_type=stored.content_type,
        pi_ocr_value=pi_ocr_value,
        pi_ocr_confidence=pi_ocr_confidence,
        captured_at=captured_at or datetime.now(UTC),
    )
    db.add(capture)
    db.flush()
    audit(db, robot_device_actor(db), "robot_capture_received")
    db.commit()
    db.refresh(capture)
    return capture_data(capture)


@router.get("/captures")
def captures(db: DB, _: ActiveAdmin):
    return [
        capture_data(item)
        for item in db.scalars(select(RobotCapture).order_by(RobotCapture.received_at.desc())).all()
    ]


@router.get("/captures/{capture_id}")
def capture(capture_id: int, db: DB, _: ActiveAdmin):
    item = db.get(RobotCapture, capture_id)
    if item is None:
        raise HTTPException(404, "Robot capture not found")
    return capture_data(item)


@router.get("/captures/{capture_id}/image")
def capture_image(capture_id: int, db: DB, _: ActiveAdmin, storage: Storage):
    item = db.get(RobotCapture, capture_id)
    if item is None or (content := storage.read(item.image_key)) is None:
        raise HTTPException(404, "Robot capture image not found")
    return Response(content, media_type=item.image_content_type)


@router.post("/captures/{capture_id}/discard")
def discard(capture_id: int, db: DB, _: ActiveAdmin):
    item = db.get(RobotCapture, capture_id)
    if item is None:
        raise HTTPException(404, "Robot capture not found")
    if item.status != RobotCaptureStatus.UNASSIGNED:
        raise HTTPException(409, "Capture is no longer unassigned")
    item.status = RobotCaptureStatus.DISCARDED
    audit(db, _, "robot_capture_discarded")
    db.commit()
    db.refresh(item)
    return capture_data(item)


@router.post("/captures/{capture_id}/server-ocr")
def server_ocr(capture_id: int, db: DB, _: ActiveAdmin, storage: Storage, reader: Reader):
    item = db.get(RobotCapture, capture_id)
    if item is None:
        raise HTTPException(404, "Robot capture not found")
    if item.status == RobotCaptureStatus.DISCARDED:
        raise HTTPException(409, "Discarded capture cannot be processed")
    image = storage.read(item.image_key)
    if image is None:
        raise HTTPException(404, "Robot capture image not found")
    meter_type = MeterType.ELECTRICITY
    if item.submitted_reading_id:
        reading = db.get(MeterReading, item.submitted_reading_id)
        if reading is not None:
            meter = db.get(Meter, reading.meter_id)
            if meter is not None:
                meter_type = meter.type
    result = reader.read(image, meter_type, {"robot_capture_id": str(item.id)})
    item.server_ocr_value = result.value
    if item.submitted_reading_id:
        reading = db.get(MeterReading, item.submitted_reading_id)
        if reading is not None:
            # This is a review candidate only. It never changes Pi OCR or verification state.
            reading.server_ocr_value = result.value
    audit(db, _, "robot_capture_server_ocr_requested")
    db.commit()
    db.refresh(item)
    return capture_data(item)


@router.post("/captures/{capture_id}/submit")
def submit(capture_id: int, body: CaptureSubmit, db: DB, admin: ActiveAdmin):
    item = db.get(RobotCapture, capture_id)
    if item is None:
        raise HTTPException(404, "Robot capture not found")
    if item.status != RobotCaptureStatus.UNASSIGNED:
        raise HTTPException(409, "Capture is no longer unassigned")
    room = db.scalar(select(Room).where(Room.room_number == body.room_number.strip()))
    if room is None:
        raise HTTPException(404, "Room not found")
    meters = db.scalars(
        select(Meter).where(
            Meter.room_id == room.id, Meter.type == body.meter_type, Meter.is_active
        )
    ).all()
    if len(meters) != 1:
        raise HTTPException(409, "Exactly one active meter of this type is required")
    reading = MeterReading(
        meter_id=meters[0].id,
        captured_at=item.captured_at,
        source=ReadingSource.ROBOT,
        raw_image_key=item.image_key,
        raw_image_content_type=item.image_content_type,
        ocr_value=item.pi_ocr_value,
        ocr_confidence=item.pi_ocr_confidence,
        ocr_source=OcrSource.PI,
        ocr_engine="raspberry_pi",
        verification_status=VerificationStatus.PENDING,
    )
    db.add(reading)
    db.flush()
    item.status = RobotCaptureStatus.SUBMITTED
    item.submitted_reading_id = reading.id
    audit(db, admin, "robot_capture_submitted", room_id=room.id)
    db.commit()
    return {"capture": capture_data(item), "reading_id": reading.id}


async def device_socket(websocket: WebSocket, device: str, expected_token: str | None):
    if not expected_token or websocket.query_params.get("token") != expected_token:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    hub.connections[device] = websocket
    hub.last_seen[device] = datetime.now(UTC)
    try:
        while True:
            await websocket.receive_json()
            hub.last_seen[device] = datetime.now(UTC)
    except WebSocketDisconnect:
        pass
    finally:
        if hub.connections.get(device) is websocket:
            hub.connections.pop(device, None)


@router.websocket("/device/esp32")
async def esp32_socket(websocket: WebSocket):
    await device_socket(
        websocket,
        "esp32",
        get_settings().robot_esp32_token.get_secret_value()
        if get_settings().robot_esp32_token
        else None,
    )


@router.websocket("/device/pi")
async def pi_socket(websocket: WebSocket):
    await device_socket(
        websocket,
        "pi",
        get_settings().robot_pi_token.get_secret_value() if get_settings().robot_pi_token else None,
    )
