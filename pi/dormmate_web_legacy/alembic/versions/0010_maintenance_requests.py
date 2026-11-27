"""Add resident-owned maintenance requests.

Revision ID: 0010_maintenance_requests
Revises: 0009_notification_attempts
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0010_maintenance_requests"
down_revision = "0009_notification_attempts"
branch_labels = None
depends_on = None


def upgrade() -> None:
    category = postgresql.ENUM(
        "plumbing",
        "electrical",
        "air_conditioning",
        "furniture",
        "internet",
        "other",
        name="maintenance_category",
        create_type=False,
    )

    request_status = postgresql.ENUM(
        "open",
        "in_progress",
        "resolved",
        "cancelled",
        name="maintenance_status",
        create_type=False,
    )

    bind = op.get_bind()

    # Create PostgreSQL enum types once.
    # checkfirst=True also makes this safe if a previous interrupted
    # migration happened to leave the enum type behind.
    category.create(bind, checkfirst=True)
    request_status.create(bind, checkfirst=True)

    op.create_table(
        "maintenance_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "room_id",
            sa.Integer(),
            sa.ForeignKey("rooms.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "resident_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("category", category, nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.String(length=4000), nullable=False),
        sa.Column("image_key", sa.String(length=500)),
        sa.Column("image_content_type", sa.String(length=100)),
        sa.Column(
            "status",
            request_status,
            nullable=False,
            server_default="open",
        ),
        sa.Column("admin_note", sa.String(length=2000)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("resolved_at", sa.DateTime(timezone=True)),
    )

    op.create_index(
        "ix_maintenance_requests_room_id",
        "maintenance_requests",
        ["room_id"],
    )
    op.create_index(
        "ix_maintenance_requests_resident_id",
        "maintenance_requests",
        ["resident_id"],
    )
    op.create_index(
        "ix_maintenance_requests_room_status",
        "maintenance_requests",
        ["room_id", "status"],
    )


def downgrade() -> None:
    # PostgreSQL permits defensive index removal, which also recovers cleanly
    # from an interrupted development migration.
    op.execute("DROP INDEX IF EXISTS ix_maintenance_requests_room_status")
    op.execute("DROP INDEX IF EXISTS ix_maintenance_requests_resident_id")
    op.execute("DROP INDEX IF EXISTS ix_maintenance_requests_room_id")
    op.execute("DROP TABLE IF EXISTS maintenance_requests")

    bind = op.get_bind()

    request_status = postgresql.ENUM(
        "open",
        "in_progress",
        "resolved",
        "cancelled",
        name="maintenance_status",
        create_type=False,
    )
    category = postgresql.ENUM(
        "plumbing",
        "electrical",
        "air_conditioning",
        "furniture",
        "internet",
        "other",
        name="maintenance_category",
        create_type=False,
    )

    request_status.drop(bind, checkfirst=True)
    category.drop(bind, checkfirst=True)
