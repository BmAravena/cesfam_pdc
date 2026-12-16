from datetime import datetime

from pydantic import Field, IPvAnyAddress

from backend.api.v1.schemas.common import ORMModel


class AuditoriaLogCreate(ORMModel):
    id_usuario: int | None = Field(default=None, gt=0)
    id_establecimiento: int | None = Field(default=None, gt=0)
    accion: str = Field(min_length=1, max_length=150)
    ip_origen: IPvAnyAddress | None = None


class AuditoriaLogResponse(ORMModel):
    """El log es append-only: no existe schema de actualización."""

    id_log: int
    id_usuario: int | None
    id_establecimiento: int | None
    accion: str
    timestamp: datetime
    ip_origen: IPvAnyAddress | None
    # Nombre actual del usuario referenciado (se resuelve vía join en la
    # consulta). Puede ser None si el usuario ya no existe.
    nombre_usuario: str | None = None
