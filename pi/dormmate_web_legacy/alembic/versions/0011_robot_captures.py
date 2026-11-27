"""Add temporary robot capture records."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0011_robot_captures"
down_revision = "0010_maintenance_requests"
branch_labels = None
depends_on = None


def upgrade() -> None:
    status = postgresql.ENUM(
        "unassigned",
        "submitted",
        "discarded",
        name="robot_capture_status",
        create_type=False,
    )

    bind = op.get_bind()

    # Create the PostgreSQL enum exactly once.
    # checkfirst=True also handles a previous interrupted migration
    # that may already have created the enum type.
    status.create(bind, checkfirst=True)

    op.create_table(
        "robot_captures",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "image_key",
            sa.String(length=500),
            nullable=False,
        ),
        sa.Column(
            "image_content_type",
            sa.String(length=100),
            nullable=False,
        ),
        sa.Column(
            "pi_ocr_value",
            sa.Numeric(14, 3),
        ),
        sa.Column(
            "pi_ocr_confidence",
            sa.Numeric(5, 4),
        ),
        sa.Column(
            "captured_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column(
            "received_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "status",
            status,
            nullable=False,
            server_default="unassigned",
        ),
    )


def downgrade() -> None:
    op.drop_table("robot_captures")

    status = postgresql.ENUM(
        "unassigned",
        "submitted",
        "discarded",
        name="robot_capture_status",
        create_type=False,
    )

    status.drop(op.get_bind(), checkfirst=True)
