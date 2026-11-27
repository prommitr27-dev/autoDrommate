"""Track bill-ready notification delivery."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0007_notification_deliveries"
down_revision = "0006_bill_reading_evidence"
branch_labels = None
depends_on = None


def upgrade():
    status = postgresql.ENUM(
        "pending", "sent", "failed", "skipped", name="notification_status", create_type=False
    )
    status.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "notification_deliveries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "bill_id", sa.Integer(), sa.ForeignKey("bills.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column(
            "resident_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("channel", sa.String(50), server_default=sa.text("'line'"), nullable=False),
        sa.Column("status", status, server_default=sa.text("'pending'"), nullable=False),
        sa.Column("attempted_at", sa.DateTime(timezone=True)),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.Column("failure_code", sa.String(100)),
        sa.Column("safe_failure_message", sa.String(500)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("bill_id", "channel"),
    )


def downgrade():
    op.drop_table("notification_deliveries")
    postgresql.ENUM(name="notification_status").drop(op.get_bind(), checkfirst=True)
