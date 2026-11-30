"""Initial users, permanent rooms, and occupancy history."""

import sqlalchemy as sa

from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(100), nullable=False),
        sa.Column("full_name", sa.String(200), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.Enum("admin", "resident", name="user_role"), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("must_change_password", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("line_user_id", sa.String(255), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("username"),
        sa.UniqueConstraint("line_user_id"),
    )
    op.create_table(
        "rooms",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("room_number", sa.String(50), nullable=False),
        sa.Column("floor", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.UniqueConstraint("room_number"),
    )
    op.create_table(
        "room_assignment",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "room_id", sa.Integer(), sa.ForeignKey("rooms.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column(
            "resident_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "move_in_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("move_out_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("move_out_at IS NULL OR move_out_at >= move_in_at", name="valid_dates"),
    )
    op.create_index("ix_room_assignment_room_id", "room_assignment", ["room_id"])
    op.create_index("ix_room_assignment_resident_id", "room_assignment", ["resident_id"])
    for column, suffix in [("room_id", "room"), ("resident_id", "resident")]:
        op.create_index(
            f"uq_room_assignment_active_{suffix}",
            "room_assignment",
            [column],
            unique=True,
            postgresql_where=sa.text("move_out_at IS NULL"),
        )


def downgrade() -> None:
    op.drop_table("room_assignment")
    op.drop_table("rooms")
    op.drop_table("users")
    sa.Enum(name="user_role").drop(op.get_bind(), checkfirst=True)
