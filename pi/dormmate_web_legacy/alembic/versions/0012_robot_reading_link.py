"""Preserve robot OCR origin and submitted reading link."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0012_robot_reading_link"
down_revision = "0011_robot_captures"
branch_labels = None
depends_on = None


def upgrade() -> None:
    source = postgresql.ENUM("server", "pi", name="ocr_source", create_type=False)
    source.create(op.get_bind(), checkfirst=True)
    op.add_column("meter_readings", sa.Column("ocr_source", source))
    op.add_column(
        "robot_captures",
        sa.Column(
            "submitted_reading_id",
            sa.Integer(),
            sa.ForeignKey("meter_readings.id", ondelete="RESTRICT"),
        ),
    )


def downgrade() -> None:
    op.drop_column("robot_captures", "submitted_reading_id")
    op.drop_column("meter_readings", "ocr_source")
    postgresql.ENUM("server", "pi", name="ocr_source", create_type=False).drop(
        op.get_bind(), checkfirst=True
    )
