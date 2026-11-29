from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.session import Base

if TYPE_CHECKING:
    from backend.db.models.usuario import Usuario


class PasswordResetToken(Base):
    """Token de un solo uso para restablecer la contraseña.

    Se guarda solo el hash SHA-256 del token: si la base se filtra, los
    enlaces pendientes no pueden reconstruirse.
    """

    __tablename__ = "password_reset_token"
    __table_args__ = (
        Index("idx_password_reset_usuario", "id_usuario"),
        UniqueConstraint(
            "token_hash",
            name="uq_password_reset_token_hash",
        ),
    )

    id_token: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    id_usuario: Mapped[int] = mapped_column(
        ForeignKey("usuario.id_usuario", ondelete="CASCADE")
    )
    token_hash: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Se marca al usarlo o al invalidarlo por pedir uno nuevo.
    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    ip_origen: Mapped[str | None] = mapped_column(INET, nullable=True)

    usuario: Mapped["Usuario"] = relationship(lazy="raise")
