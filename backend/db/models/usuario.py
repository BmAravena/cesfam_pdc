from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.session import Base

if TYPE_CHECKING:
    from backend.db.models.auditoria_log import AuditoriaLog
    from backend.db.models.establecimiento import Establecimiento
    from backend.db.models.rol import Rol


class Usuario(Base):
    """Personal administrativo y de salud."""

    __tablename__ = "usuario"
    __table_args__ = (
        Index("idx_usuario_rol", "id_rol"),
        Index("idx_usuario_establecimiento", "id_establecimiento"),
    )

    id_usuario: Mapped[int] = mapped_column(primary_key=True)
    rut: Mapped[str] = mapped_column(String(12), unique=True)
    nombre: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(120), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    id_rol: Mapped[int] = mapped_column(
        ForeignKey("rol.id_rol", ondelete="RESTRICT")
    )
    # Nulo para roles con alcance global (Administrador / Encargado Comunal):
    # solo el Funcionario Local queda amarrado a una sede.
    id_establecimiento: Mapped[int | None] = mapped_column(
        ForeignKey("establecimiento.id_establecimiento", ondelete="RESTRICT"),
        nullable=True,
    )
    # Borrado lógico: los usuarios dados de baja se conservan para no perder
    # la trazabilidad de auditoria_log ni liberar RUT/email.
    activo: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true"),
    )
    fecha_baja: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    # Se incrementa al cambiar la contraseña. Los JWT incluyen este valor y
    # dejan de ser válidos si no coincide con el de la base de datos.
    token_version: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default=text("0"),
    )

    # `rol` se mantiene en selectin: es necesario para la autorización RBAC
    # en casi todos los endpoints y se resuelve en una sola query adicional.
    rol: Mapped["Rol"] = relationship(back_populates="usuarios", lazy="selectin")
    # El resto NO se carga automáticamente: antes cada usuario arrastraba su
    # establecimiento (con todos sus requerimientos/encuestas/logs) y toda su
    # auditoría, multiplicando las consultas por request.
    establecimiento: Mapped["Establecimiento | None"] = relationship(
        back_populates="usuarios",
        lazy="raise",
    )
    auditorias: Mapped[list["AuditoriaLog"]] = relationship(
        back_populates="usuario",
        lazy="raise",
    )

    def __repr__(self) -> str:
        return f"<Usuario id={self.id_usuario} rut={self.rut!r}>"
