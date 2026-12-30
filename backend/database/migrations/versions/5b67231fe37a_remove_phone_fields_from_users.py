"""remove phone fields from users

Revision ID: <Alembic yaratgan ID>
Revises: 887067c9a904
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "<Alembic yaratgan ID>"
down_revision: Union[str, Sequence[str], None] = "887067c9a904"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Avval phone indexini olib tashlaymiz
    op.drop_index(
        op.f("ix_users_phone"),
        table_name="users",
    )

    # Keyin eski ustunlarni olib tashlaymiz
    op.drop_column("users", "phone_verified")
    op.drop_column("users", "phone")


def downgrade() -> None:
    # Eski ustunlarni qayta yaratish
    op.add_column(
        "users",
        sa.Column(
            "phone",
            sa.String(length=20),
            nullable=True,
        ),
    )

    op.add_column(
        "users",
        sa.Column(
            "phone_verified",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )

    op.create_index(
        op.f("ix_users_phone"),
        "users",
        ["phone"],
        unique=True,
    )