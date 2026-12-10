from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Index, String, func, text
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column

from backend.db.session import Base


class IntentoLogin(Base):
    """Registro acotado de intentos de login para mitigar fuerza bruta.

    No guarda el correo en claro: se conserva solo su hash SHA-256. La
    retención es breve (configurable) y las filas se purgan al registrar
    nuevos intentos.
    """

    __tablename__ = "intento_login"
    __table_args__ = (
        Index("idx_intento_login_email_fecha", "email_hash", "fecha"),
        Index("idx_intento_login_ip_fecha", "ip_origen", "fecha"),
    )

    id_intento: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    email_hash: Mapped[str] = mapped_column(String(64))
    ip_origen: Mapped[str | None] = mapped_column(INET, nullable=True)
    exitoso: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
    )
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
