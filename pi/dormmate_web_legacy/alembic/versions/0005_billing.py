"""Add rate snapshots, billing cycles, bills, and blocking issues.

Revision ID: 0005_billing
Revises: 0004_ocr_processing
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0005_billing"
down_revision = "0004_ocr_processing"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for name, values in (
        ("billing_cycle_status", ("draft", "review", "finalized")),
        ("bill_status", ("draft", "issued")),
        ("bill_calculation_status", ("ready", "requires_review")),
    ):
        postgresql.ENUM(*values, name=name, create_type=False).create(
            op.get_bind(), checkfirst=True
        )

    op.add_column(
        "rooms",
        sa.Column("monthly_rent", sa.Numeric(14, 2), server_default=sa.text("0"), nullable=False),
    )
    op.create_table(
        "billing_rates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("electricity_rate", sa.Numeric(14, 4), nullable=False),
        sa.Column("water_rate", sa.Numeric(14, 4), nullable=False),
        sa.Column("fixed_fees", sa.Numeric(14, 2), server_default=sa.text("0"), nullable=False),
        sa.Column("effective_from", sa.DateTime(timezone=True), nullable=False),
        sa.Column("effective_to", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "effective_to IS NULL OR effective_to >= effective_from", name="valid_effective_dates"
        ),
    )
    cycle_status = postgresql.ENUM(
        "draft", "review", "finalized", name="billing_cycle_status", create_type=False
    )
    bill_status = postgresql.ENUM("draft", "issued", name="bill_status", create_type=False)
    calculation_status = postgresql.ENUM(
        "ready", "requires_review", name="bill_calculation_status", create_type=False
    )
    op.create_table(
        "billing_cycles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("month", sa.Integer(), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", cycle_status, server_default=sa.text("'draft'"), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("finalized_at", sa.DateTime(timezone=True)),
        sa.Column("finalized_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT")),
        sa.UniqueConstraint("year", "month"),
        sa.CheckConstraint("month >= 1 AND month <= 12", name="valid_month"),
        sa.CheckConstraint("period_end >= period_start", name="valid_period"),
    )
    op.create_table(
        "bills",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "billing_cycle_id",
            sa.Integer(),
            sa.ForeignKey("billing_cycles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "room_id", sa.Integer(), sa.ForeignKey("rooms.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column("resident_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT")),
        sa.Column("resident_name_snapshot", sa.String(200)),
        sa.Column("room_number_snapshot", sa.String(50), nullable=False),
        sa.Column("electricity_previous", sa.Numeric(14, 3)),
        sa.Column("electricity_current", sa.Numeric(14, 3)),
        sa.Column("electricity_usage", sa.Numeric(14, 3)),
        sa.Column("water_previous", sa.Numeric(14, 3)),
        sa.Column("water_current", sa.Numeric(14, 3)),
        sa.Column("water_usage", sa.Numeric(14, 3)),
        sa.Column("electricity_rate", sa.Numeric(14, 4)),
        sa.Column("water_rate", sa.Numeric(14, 4)),
        sa.Column("room_rent", sa.Numeric(14, 2), nullable=False),
        sa.Column("fixed_fees", sa.Numeric(14, 2), nullable=False),
        sa.Column("electricity_amount", sa.Numeric(14, 2)),
        sa.Column("water_amount", sa.Numeric(14, 2)),
        sa.Column("total_amount", sa.Numeric(14, 2)),
        sa.Column("status", bill_status, server_default=sa.text("'draft'"), nullable=False),
        sa.Column(
            "calculation_status",
            calculation_status,
            server_default=sa.text("'requires_review'"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("finalized_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("billing_cycle_id", "room_id"),
    )
    op.create_table(
        "bill_issues",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "bill_id", sa.Integer(), sa.ForeignKey("bills.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column("code", sa.String(100), nullable=False),
        sa.Column("message", sa.String(500), nullable=False),
        sa.Column("is_blocking", sa.Boolean(), server_default=sa.true(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("bill_issues")
    op.drop_table("bills")
    op.drop_table("billing_cycles")
    op.drop_table("billing_rates")
    op.drop_column("rooms", "monthly_rent")
    for name in ("bill_calculation_status", "bill_status", "billing_cycle_status"):
        postgresql.ENUM(name=name).drop(op.get_bind(), checkfirst=True)
