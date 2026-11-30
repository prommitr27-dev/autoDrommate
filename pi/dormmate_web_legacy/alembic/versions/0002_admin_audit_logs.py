"""Add audit records for sensitive administrator actions."""

import sqlalchemy as sa

from alembic import op

revision = "0002_admin_audit_logs"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "actor_admin_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column(
            "resident_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "room_id", sa.Integer(), sa.ForeignKey("rooms.id", ondelete="RESTRICT"), nullable=True
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_audit_logs_actor_admin_id", "audit_logs", ["actor_admin_id"])
    op.create_index("ix_audit_logs_resident_id", "audit_logs", ["resident_id"])
    op.create_index("ix_audit_logs_room_id", "audit_logs", ["room_id"])


def downgrade() -> None:
    op.drop_table("audit_logs")
