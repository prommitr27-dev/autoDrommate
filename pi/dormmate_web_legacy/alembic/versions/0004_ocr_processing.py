"""Track OCR processing separately from human verification."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0004_ocr_processing"
down_revision = "0003_meters_and_readings"
branch_labels = None
depends_on = None


def upgrade() -> None:
    status_type = postgresql.ENUM(
        "not_processed",
        "processing",
        "succeeded",
        "failed",
        name="ocr_processing_status",
        create_type=False,
    )
    status_type.create(op.get_bind(), checkfirst=True)
    op.add_column(
        "meter_readings", sa.Column("cropped_image_content_type", sa.String(50), nullable=True)
    )
    op.add_column(
        "meter_readings",
        sa.Column(
            "ocr_processing_status",
            status_type,
            server_default=sa.text("'not_processed'"),
            nullable=False,
        ),
    )
    op.add_column("meter_readings", sa.Column("ocr_engine", sa.String(100), nullable=True))
    op.add_column("meter_readings", sa.Column("ocr_error", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("meter_readings", "ocr_error")
    op.drop_column("meter_readings", "ocr_engine")
    op.drop_column("meter_readings", "ocr_processing_status")
    op.drop_column("meter_readings", "cropped_image_content_type")
    postgresql.ENUM(name="ocr_processing_status").drop(op.get_bind(), checkfirst=True)
