import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class UserRole(enum.StrEnum):
    ADMIN = "admin"
    RESIDENT = "resident"


class MeterType(enum.StrEnum):
    ELECTRICITY = "electricity"
    WATER = "water"


class ReadingSource(enum.StrEnum):
    MANUAL = "manual"
    ROBOT = "robot"


class VerificationStatus(enum.StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    CORRECTED = "corrected"


class OcrProcessingStatus(enum.StrEnum):
    NOT_PROCESSED = "not_processed"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class BillingCycleStatus(enum.StrEnum):
    DRAFT = "draft"
    REVIEW = "review"
    FINALIZED = "finalized"


class BillStatus(enum.StrEnum):
    DRAFT = "draft"
    ISSUED = "issued"


class BillCalculationStatus(enum.StrEnum):
    READY = "ready"
    REQUIRES_REVIEW = "requires_review"


class NotificationStatus(enum.StrEnum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    SKIPPED = "skipped"


class PaymentStatus(enum.StrEnum):
    UNPAID = "unpaid"
    PAID = "paid"


class PaymentMethod(enum.StrEnum):
    PROMPTPAY = "promptpay"


class MaintenanceCategory(enum.StrEnum):
    PLUMBING = "plumbing"
    ELECTRICAL = "electrical"
    AIR_CONDITIONING = "air_conditioning"
    FURNITURE = "furniture"
    INTERNET = "internet"
    OTHER = "other"


class MaintenanceStatus(enum.StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CANCELLED = "cancelled"


class RobotCaptureStatus(enum.StrEnum):
    UNASSIGNED = "unassigned"
    SUBMITTED = "submitted"
    DISCARDED = "discarded"


class OcrSource(enum.StrEnum):
    SERVER = "server"
    PI = "pi"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    full_name: Mapped[str] = mapped_column(String(200))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", values_callable=lambda roles: [r.value for r in roles])
    )
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    must_change_password: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    line_user_id: Mapped[str | None] = mapped_column(String(255), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    assignments: Mapped[list["RoomAssignment"]] = relationship(
        back_populates="resident", passive_deletes="all"
    )


class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_number: Mapped[str] = mapped_column(String(50), unique=True)
    floor: Mapped[int] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    monthly_rent: Mapped[Decimal] = mapped_column(Numeric(14, 2), server_default=text("0"))
    assignments: Mapped[list["RoomAssignment"]] = relationship(
        back_populates="room", passive_deletes="all"
    )
    meters: Mapped[list["Meter"]] = relationship(back_populates="room", passive_deletes="all")


class RoomAssignment(Base):
    __tablename__ = "room_assignment"
    __table_args__ = (
        CheckConstraint("move_out_at IS NULL OR move_out_at >= move_in_at", name="valid_dates"),
        Index(
            "uq_room_assignment_active_room",
            "room_id",
            unique=True,
            postgresql_where=text("move_out_at IS NULL"),
        ),
        Index(
            "uq_room_assignment_active_resident",
            "resident_id",
            unique=True,
            postgresql_where=text("move_out_at IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="RESTRICT"), index=True)
    resident_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    move_in_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    move_out_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    room: Mapped[Room] = relationship(back_populates="assignments")
    resident: Mapped[User] = relationship(back_populates="assignments")


class AuditLog(Base):
    """Append-only record of sensitive administrative actions; never stores secrets."""

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor_admin_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    action: Mapped[str] = mapped_column(String(100))
    resident_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    room_id: Mapped[int | None] = mapped_column(
        ForeignKey("rooms.id", ondelete="RESTRICT"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Meter(Base):
    __tablename__ = "meters"
    __table_args__ = (
        CheckConstraint(
            "retired_at IS NULL OR installed_at IS NULL OR retired_at >= installed_at",
            name="valid_lifecycle_dates",
        ),
        Index(
            "uq_meters_active_room_type",
            "room_id",
            "type",
            unique=True,
            postgresql_where=text("is_active"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="RESTRICT"), index=True)
    type: Mapped[MeterType] = mapped_column(
        Enum(
            MeterType,
            name="meter_type",
            values_callable=lambda values: [item.value for item in values],
        )
    )
    serial_number: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    installed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    retired_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    room: Mapped[Room] = relationship(back_populates="meters")
    readings: Mapped[list["MeterReading"]] = relationship(
        back_populates="meter", passive_deletes="all", order_by="MeterReading.captured_at.desc()"
    )


class MeterReading(Base):
    __tablename__ = "meter_readings"
    __table_args__ = (
        CheckConstraint(
            "ocr_confidence IS NULL OR (ocr_confidence >= 0 AND ocr_confidence <= 1)",
            name="valid_ocr_confidence",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    meter_id: Mapped[int] = mapped_column(ForeignKey("meters.id", ondelete="RESTRICT"), index=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    source: Mapped[ReadingSource] = mapped_column(
        Enum(
            ReadingSource,
            name="reading_source",
            values_callable=lambda values: [item.value for item in values],
        )
    )
    raw_image_key: Mapped[str] = mapped_column(String(500))
    raw_image_content_type: Mapped[str] = mapped_column(String(50))
    cropped_image_key: Mapped[str | None] = mapped_column(String(500))
    cropped_image_content_type: Mapped[str | None] = mapped_column(String(50))
    ocr_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    ocr_confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    ocr_processing_status: Mapped[OcrProcessingStatus] = mapped_column(
        Enum(
            OcrProcessingStatus,
            name="ocr_processing_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'not_processed'"),
    )
    ocr_engine: Mapped[str | None] = mapped_column(String(100))
    ocr_source: Mapped[OcrSource | None] = mapped_column(
        Enum(
            OcrSource,
            name="ocr_source",
            values_callable=lambda values: [item.value for item in values],
        )
    )
    # A server candidate must never overwrite the Pi candidate stored in ocr_value.
    server_ocr_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    ocr_error: Mapped[str | None] = mapped_column(String(500))
    verified_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    verification_status: Mapped[VerificationStatus] = mapped_column(
        Enum(
            VerificationStatus,
            name="verification_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'pending'"),
    )
    verified_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    meter: Mapped[Meter] = relationship(back_populates="readings")


class BillingRate(Base):
    __tablename__ = "billing_rates"
    __table_args__ = (
        CheckConstraint(
            "effective_to IS NULL OR effective_to >= effective_from",
            name="valid_effective_dates",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    electricity_rate: Mapped[Decimal] = mapped_column(Numeric(14, 4))
    water_rate: Mapped[Decimal] = mapped_column(Numeric(14, 4))
    fixed_fees: Mapped[Decimal] = mapped_column(Numeric(14, 2), server_default=text("0"))
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    effective_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class BillingCycle(Base):
    __tablename__ = "billing_cycles"
    __table_args__ = (
        UniqueConstraint("year", "month"),
        CheckConstraint("month >= 1 AND month <= 12", name="valid_month"),
        CheckConstraint("period_end >= period_start", name="valid_period"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    year: Mapped[int] = mapped_column(Integer)
    month: Mapped[int] = mapped_column(Integer)
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[BillingCycleStatus] = mapped_column(
        Enum(
            BillingCycleStatus,
            name="billing_cycle_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'draft'"),
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finalized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finalized_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    bills: Mapped[list["Bill"]] = relationship(
        back_populates="billing_cycle", passive_deletes="all"
    )


class Bill(Base):
    __tablename__ = "bills"
    __table_args__ = (UniqueConstraint("billing_cycle_id", "room_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    billing_cycle_id: Mapped[int] = mapped_column(
        ForeignKey("billing_cycles.id", ondelete="RESTRICT")
    )
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="RESTRICT"))
    resident_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    resident_name_snapshot: Mapped[str | None] = mapped_column(String(200))
    room_number_snapshot: Mapped[str] = mapped_column(String(50))
    electricity_previous: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    electricity_previous_reading_id: Mapped[int | None] = mapped_column(
        ForeignKey("meter_readings.id", ondelete="RESTRICT")
    )
    electricity_current: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    electricity_current_reading_id: Mapped[int | None] = mapped_column(
        ForeignKey("meter_readings.id", ondelete="RESTRICT")
    )
    electricity_usage: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    water_previous: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    water_previous_reading_id: Mapped[int | None] = mapped_column(
        ForeignKey("meter_readings.id", ondelete="RESTRICT")
    )
    water_current: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    water_current_reading_id: Mapped[int | None] = mapped_column(
        ForeignKey("meter_readings.id", ondelete="RESTRICT")
    )
    water_usage: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    electricity_rate: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    water_rate: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    room_rent: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    fixed_fees: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    electricity_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    water_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    total_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    status: Mapped[BillStatus] = mapped_column(
        Enum(
            BillStatus,
            name="bill_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'draft'"),
    )
    calculation_status: Mapped[BillCalculationStatus] = mapped_column(
        Enum(
            BillCalculationStatus,
            name="bill_calculation_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'requires_review'"),
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finalized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    billing_cycle: Mapped[BillingCycle] = relationship(back_populates="bills")
    issues: Mapped[list["BillIssue"]] = relationship(back_populates="bill", passive_deletes="all")
    payment: Mapped["PaymentRecord | None"] = relationship(back_populates="bill", uselist=False)


class BillIssue(Base):
    __tablename__ = "bill_issues"
    id: Mapped[int] = mapped_column(primary_key=True)
    bill_id: Mapped[int] = mapped_column(ForeignKey("bills.id", ondelete="RESTRICT"))
    code: Mapped[str] = mapped_column(String(100))
    message: Mapped[str] = mapped_column(String(500))
    is_blocking: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    bill: Mapped[Bill] = relationship(back_populates="issues")


class NotificationDelivery(Base):
    __tablename__ = "notification_deliveries"
    __table_args__ = (UniqueConstraint("bill_id", "channel"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    bill_id: Mapped[int] = mapped_column(ForeignKey("bills.id", ondelete="RESTRICT"))
    resident_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    channel: Mapped[str] = mapped_column(String(50), server_default=text("'line'"))
    status: Mapped[NotificationStatus] = mapped_column(
        Enum(
            NotificationStatus,
            name="notification_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'pending'"),
    )
    attempted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    attempt_count: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    resend_count: Mapped[int] = mapped_column(Integer, server_default=text("0"))
    failure_code: Mapped[str | None] = mapped_column(String(100))
    safe_failure_message: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class PaymentRecord(Base):
    __tablename__ = "payment_records"
    __table_args__ = (UniqueConstraint("bill_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    bill_id: Mapped[int] = mapped_column(ForeignKey("bills.id", ondelete="RESTRICT"))
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(
            PaymentStatus,
            name="payment_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'unpaid'"),
    )
    method: Mapped[PaymentMethod] = mapped_column(
        Enum(
            PaymentMethod,
            name="payment_method",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'promptpay'"),
    )
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    confirmed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    reference_note: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    bill: Mapped[Bill] = relationship(back_populates="payment")


class MaintenanceRequest(Base):
    """Resident-owned maintenance work, retained independently of occupancy changes."""

    __tablename__ = "maintenance_requests"
    __table_args__ = (Index("ix_maintenance_requests_room_status", "room_id", "status"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="RESTRICT"), index=True)
    resident_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    category: Mapped[MaintenanceCategory] = mapped_column(
        Enum(
            MaintenanceCategory,
            name="maintenance_category",
            values_callable=lambda values: [item.value for item in values],
        )
    )
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(4000))
    image_key: Mapped[str | None] = mapped_column(String(500))
    image_content_type: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[MaintenanceStatus] = mapped_column(
        Enum(
            MaintenanceStatus,
            name="maintenance_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'open'"),
    )
    admin_note: Mapped[str | None] = mapped_column(String(2000))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    room: Mapped[Room] = relationship()
    resident: Mapped[User] = relationship()


class RobotCapture(Base):
    __tablename__ = "robot_captures"
    id: Mapped[int] = mapped_column(primary_key=True)
    image_key: Mapped[str] = mapped_column(String(500))
    image_content_type: Mapped[str] = mapped_column(String(100))
    pi_ocr_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    pi_ocr_confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    server_ocr_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    status: Mapped[RobotCaptureStatus] = mapped_column(
        Enum(
            RobotCaptureStatus,
            name="robot_capture_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        server_default=text("'unassigned'"),
    )
    submitted_reading_id: Mapped[int | None] = mapped_column(
        ForeignKey("meter_readings.id", ondelete="RESTRICT")
    )
