"""recuperación de contraseña con tokens de un solo uso

Agrega ``usuario.token_version`` (para invalidar JWT al cambiar la
contraseña) y la tabla ``password_reset_token``, que guarda solo el hash
SHA-256 del token enviado por correo.

Revision ID: c7d8e9f0a1b2
Revises: d4e5f6a7b8c9
Create Date: 2026-11-27 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "c7d8e9f0a1b2"
down_revision: Union[str, Sequence[str], None] = "d4e5f6a7b8c9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "usuario",
        sa.Column(
            "token_version",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )

    op.create_table(
        "password_reset_token",
        sa.Column("id_token", sa.BigInteger(), primary_key=True),
        sa.Column(
            "id_usuario",
            sa.Integer(),
            sa.ForeignKey(
                "usuario.id_usuario",
                ondelete="CASCADE",
            ),
            nullable=False,
        ),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column(
            "expires_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column(
            "used_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("ip_origen", postgresql.INET(), nullable=True),
        sa.UniqueConstraint("token_hash", name="uq_password_reset_token_hash"),
    )
    op.create_index(
        "idx_password_reset_usuario",
        "password_reset_token",
        ["id_usuario"],
    )


def downgrade() -> None:
    op.drop_index(
        "idx_password_reset_usuario",
        table_name="password_reset_token",
    )
    op.drop_table("password_reset_token")
    op.drop_column("usuario", "token_version")
