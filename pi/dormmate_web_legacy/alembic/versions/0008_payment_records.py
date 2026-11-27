"""Add immutable issued-bill payment records."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0008_payment_records"
down_revision = "0007_notification_deliveries"
branch_labels = None
depends_on = None


def upgrade() -> None:
    payment_status = postgresql.ENUM("unpaid", "paid", name="payment_status", create_type=False)
    payment_method = postgresql.ENUM("promptpay", name="payment_method", create_type=False)
    bind = op.get_bind()
    payment_status.create(bind, checkfirst=True)
    payment_method.create(bind, checkfirst=True)
    op.create_table(
        "payment_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "bill_id", sa.Integer(), sa.ForeignKey("bills.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column("amount", sa.Numeric(14, 2), nullable=False),
        sa.Column("status", payment_status, server_default=sa.text("'unpaid'"), nullable=False),
        sa.Column("method", payment_method, server_default=sa.text("'promptpay'"), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True)),
        sa.Column("confirmed_at", sa.DateTime(timezone=True)),
        sa.Column("confirmed_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT")),
        sa.Column("reference_note", sa.String(500)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("bill_id"),
    )
    op.execute(
        """
        INSERT INTO payment_records (bill_id, amount, status, method)
        SELECT id, total_amount, 'unpaid', 'promptpay'
        FROM bills
        WHERE status = 'issued' AND total_amount IS NOT NULL
        """
    )


def downgrade() -> None:
    op.drop_table("payment_records")
    bind = op.get_bind()
    postgresql.ENUM(name="payment_method").drop(bind, checkfirst=True)
    postgresql.ENUM(name="payment_status").drop(bind, checkfirst=True)
