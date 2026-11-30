"""Store manual server OCR candidates independently of Pi OCR."""

import sqlalchemy as sa

from alembic import op

revision = "0013_robot_server_ocr_candidate"
down_revision = "0012_robot_reading_link"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("robot_captures", sa.Column("server_ocr_value", sa.Numeric(14, 3)))
    op.add_column("meter_readings", sa.Column("server_ocr_value", sa.Numeric(14, 3)))


def downgrade() -> None:
    op.drop_column("meter_readings", "server_ocr_value")
    op.drop_column("robot_captures", "server_ocr_value")
