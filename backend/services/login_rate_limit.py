"""Control de intentos de login para mitigar ataques de fuerza bruta.

El conteo se hace contra la tabla `intento_login`, por lo que funciona igual
con varios workers de Uvicorn (a diferencia de un contador en memoria).

Se limita por dos dimensiones:
- correo (hash): protege una cuenta concreta de un ataque dirigido;
- IP de origen: protege contra un atacante que prueba muchas cuentas.

El correo nunca se almacena en claro: solo su hash SHA-256.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone

from sqlalchemy import false, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.config import settings
from backend.db.models.intento_login import IntentoLogin


def hash_email(email: str) -> str:
    """Hash determinista del correo normalizado."""
    return hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()


class LoginRateLimitService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _ahora(self) -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _segundos_desde(
        mas_antiguo: datetime | None,
        ahora: datetime,
    ) -> int:
        if mas_antiguo is None:
            return 0
        fin = mas_antiguo + timedelta(minutes=settings.LOGIN_VENTANA_MINUTOS)
        return max(1, int((fin - ahora).total_seconds()))

    async def segundos_bloqueo(self, email: str, ip: str | None) -> int:
        """Segundos que debe esperar antes de reintentar, o 0 si no está bloqueado.

        Los conteos por correo y por IP se resuelven en una sola consulta.
        """
        email_hash = hash_email(email)
        ahora = self._ahora()
        desde = ahora - timedelta(minutes=settings.LOGIN_VENTANA_MINUTOS)

        condicion_email = IntentoLogin.email_hash == email_hash
        condicion_ip = (
            IntentoLogin.ip_origen == ip if ip is not None else false()
        )

        query = (
            select(
                func.count().filter(condicion_email).label("fallos_email"),
                func.min(IntentoLogin.fecha)
                .filter(condicion_email)
                .label("min_email"),
                func.count().filter(condicion_ip).label("fallos_ip"),
                func.min(IntentoLogin.fecha)
                .filter(condicion_ip)
                .label("min_ip"),
            )
            .select_from(IntentoLogin)
            .where(
                IntentoLogin.exitoso.is_(False),
                IntentoLogin.fecha >= desde,
            )
        )
        fila = (await self.db.execute(query)).mappings().one()

        if (
            settings.LOGIN_MAX_INTENTOS_EMAIL > 0
            and int(fila["fallos_email"] or 0)
            >= settings.LOGIN_MAX_INTENTOS_EMAIL
        ):
            return self._segundos_desde(fila["min_email"], ahora)

        if (
            ip is not None
            and settings.LOGIN_MAX_INTENTOS_IP > 0
            and int(fila["fallos_ip"] or 0) >= settings.LOGIN_MAX_INTENTOS_IP
        ):
            return self._segundos_desde(fila["min_ip"], ahora)

        return 0

    async def registrar_fallo(self, email: str, ip: str | None) -> None:
        """Inserta el fallo y purga registros vencidos en una sola sentencia."""
        ahora = self._ahora()
        limite = ahora - timedelta(hours=settings.LOGIN_RETENCION_HORAS)
        await self.db.execute(
            text(
                """
                WITH limpieza AS (
                    DELETE FROM intento_login WHERE fecha < :limite
                )
                INSERT INTO intento_login (
                    email_hash, ip_origen, exitoso, fecha
                )
                VALUES (
                    :email_hash, CAST(:ip AS inet), false, :fecha
                )
                """
            ),
            {
                "limite": limite,
                "email_hash": hash_email(email),
                "ip": ip,
                "fecha": ahora,
            },
        )

    async def registrar_exito(self, email: str) -> None:
        """Limpia fallos del correo, purga vencidos y registra el éxito."""
        ahora = self._ahora()
        limite = ahora - timedelta(hours=settings.LOGIN_RETENCION_HORAS)
        await self.db.execute(
            text(
                """
                WITH limpieza AS (
                    DELETE FROM intento_login
                    WHERE (email_hash = :email_hash AND exitoso = false)
                       OR fecha < :limite
                )
                INSERT INTO intento_login (
                    email_hash, ip_origen, exitoso, fecha
                )
                VALUES (
                    :email_hash, NULL, true, :fecha
                )
                """
            ),
            {
                "limite": limite,
                "email_hash": hash_email(email),
                "fecha": ahora,
            },
        )
