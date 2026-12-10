"""registro de intentos de login para mitigar fuerza bruta

Agrega ``intento_login``, una tabla operativa de corta retención que guarda
el hash SHA-256 del correo (nunca el correo en claro), la IP de origen y si
el intento fue exitoso. El login usa estos datos para bloquear temporalmente
por correo o por IP.

Revision ID: a1b2c3d4e5f6
Revises: c7d8e9f0a1b2
Create Date: 2026-12-10 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "c7d8e9f0a1b2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "intento_login",
        sa.Column("id_intento", sa.BigInteger(), primary_key=True),
        sa.Column("email_hash", sa.String(length=64), nullable=False),
        sa.Column("ip_origen", postgresql.INET(), nullable=True),
        sa.Column(
            "exitoso",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column(
            "fecha",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index(
        "idx_intento_login_email_fecha",
        "intento_login",
        ["email_hash", "fecha"],
    )
    op.create_index(
        "idx_intento_login_ip_fecha",
        "intento_login",
        ["ip_origen", "fecha"],
    )


def downgrade() -> None:
    op.drop_index(
        "idx_intento_login_ip_fecha",
        table_name="intento_login",
    )
    op.drop_index(
        "idx_intento_login_email_fecha",
        table_name="intento_login",
    )
    op.drop_table("intento_login")
