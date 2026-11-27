"""Track retry and resend attempts without replacing the original sent time.

Revision ID: 0009_notification_attempts
Revises: 0008_payment_records
"""

import sqlalchemy as sa

from alembic import op

revision = "0009_notification_attempts"
down_revision = "0008_payment_records"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "notification_deliveries",
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "notification_deliveries",
        sa.Column("resend_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.execute(
        "UPDATE notification_deliveries SET attempt_count = 1 WHERE attempted_at IS NOT NULL"
    )


def downgrade() -> None:
    op.drop_column("notification_deliveries", "resend_count")
    op.drop_column("notification_deliveries", "attempt_count")
