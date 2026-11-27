"""Link bill snapshots to the verified readings used as evidence.

Revision ID: 0006_bill_reading_evidence
Revises: 0005_billing
"""

import sqlalchemy as sa

from alembic import op

revision = "0006_bill_reading_evidence"
down_revision = "0005_billing"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for name in (
        "electricity_previous_reading_id",
        "electricity_current_reading_id",
        "water_previous_reading_id",
        "water_current_reading_id",
    ):
        op.add_column("bills", sa.Column(name, sa.Integer(), nullable=True))
        op.create_foreign_key(
            f"fk_bills_{name}_meter_readings",
            "bills",
            "meter_readings",
            [name],
            ["id"],
            ondelete="RESTRICT",
        )


def downgrade() -> None:
    for name in (
        "water_current_reading_id",
        "water_previous_reading_id",
        "electricity_current_reading_id",
        "electricity_previous_reading_id",
    ):
        op.drop_constraint(f"fk_bills_{name}_meter_readings", "bills", type_="foreignkey")
        op.drop_column("bills", name)
