"""Add room-owned meter and meter reading history."""

import sqlalchemy as sa

from alembic import op

revision = "0003_meters_and_readings"
down_revision = "0002_admin_audit_logs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    meter_type = sa.Enum("electricity", "water", name="meter_type")
    reading_source = sa.Enum("manual", "robot", name="reading_source")
    verification_status = sa.Enum("pending", "approved", "corrected", name="verification_status")
    op.create_table(
        "meters",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "room_id", sa.Integer(), sa.ForeignKey("rooms.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column("type", meter_type, nullable=False),
        sa.Column("serial_number", sa.String(100), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("installed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retired_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "retired_at IS NULL OR installed_at IS NULL OR retired_at >= installed_at",
            name="valid_lifecycle_dates",
        ),
    )
    op.create_index("ix_meters_room_id", "meters", ["room_id"])
    op.create_index(
        "uq_meters_active_room_type",
        "meters",
        ["room_id", "type"],
        unique=True,
        postgresql_where=sa.text("is_active"),
    )
    op.create_table(
        "meter_readings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "meter_id",
            sa.Integer(),
            sa.ForeignKey("meters.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source", reading_source, nullable=False),
        sa.Column("raw_image_key", sa.String(500), nullable=False),
        sa.Column("raw_image_content_type", sa.String(50), nullable=False),
        sa.Column("cropped_image_key", sa.String(500), nullable=True),
        sa.Column("ocr_value", sa.Numeric(14, 3), nullable=True),
        sa.Column("ocr_confidence", sa.Numeric(5, 4), nullable=True),
        sa.Column("verified_value", sa.Numeric(14, 3), nullable=True),
        sa.Column(
            "verification_status",
            verification_status,
            server_default=sa.text("'pending'"),
            nullable=False,
        ),
        sa.Column(
            "verified_by",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "ocr_confidence IS NULL OR (ocr_confidence >= 0 AND ocr_confidence <= 1)",
            name="valid_ocr_confidence",
        ),
    )
    op.create_index("ix_meter_readings_meter_id", "meter_readings", ["meter_id"])
    op.create_index("ix_meter_readings_captured_at", "meter_readings", ["captured_at"])
    op.create_index("ix_meter_readings_verified_by", "meter_readings", ["verified_by"])


def downgrade() -> None:
    op.drop_table("meter_readings")
    op.drop_table("meters")
    for name in ("verification_status", "reading_source", "meter_type"):
        sa.Enum(name=name).drop(op.get_bind(), checkfirst=True)
