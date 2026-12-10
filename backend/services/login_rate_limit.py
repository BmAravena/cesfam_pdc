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

from sqlalchemy import delete, func, select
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

    def _ventana_desde(self) -> datetime:
        return self._ahora() - timedelta(minutes=settings.LOGIN_VENTANA_MINUTOS)

    def _filtros(self, *, email_hash: str | None, ip: str | None):
        condiciones = [
            IntentoLogin.exitoso.is_(False),
            IntentoLogin.fecha >= self._ventana_desde(),
        ]
        if email_hash is not None:
            condiciones.append(IntentoLogin.email_hash == email_hash)
        if ip is not None:
            condiciones.append(IntentoLogin.ip_origen == ip)
        return condiciones

    async def _contar(self, *, email_hash: str | None = None, ip: str | None = None) -> int:
        query = (
            select(func.count())
            .select_from(IntentoLogin)
            .where(*self._filtros(email_hash=email_hash, ip=ip))
        )
        return int((await self.db.execute(query)).scalar_one())

    async def _segundos_espera(
        self,
        *,
        email_hash: str | None = None,
        ip: str | None = None,
    ) -> int:
        query = select(func.min(IntentoLogin.fecha)).where(
            *self._filtros(email_hash=email_hash, ip=ip)
        )
        mas_antiguo = (await self.db.execute(query)).scalar_one_or_none()
        if mas_antiguo is None:
            return 0
        fin = mas_antiguo + timedelta(minutes=settings.LOGIN_VENTANA_MINUTOS)
        segundos = int((fin - self._ahora()).total_seconds())
        return max(1, segundos)

    async def segundos_bloqueo(self, email: str, ip: str | None) -> int:
        """Segundos que debe esperar antes de reintentar, o 0 si no está bloqueado."""
        email_hash = hash_email(email)

        if (
            settings.LOGIN_MAX_INTENTOS_EMAIL > 0
            and await self._contar(email_hash=email_hash)
            >= settings.LOGIN_MAX_INTENTOS_EMAIL
        ):
            return await self._segundos_espera(email_hash=email_hash)

        if (
            ip is not None
            and settings.LOGIN_MAX_INTENTOS_IP > 0
            and await self._contar(ip=ip) >= settings.LOGIN_MAX_INTENTOS_IP
        ):
            return await self._segundos_espera(ip=ip)

        return 0

    async def registrar_fallo(self, email: str, ip: str | None) -> None:
        self.db.add(
            IntentoLogin(
                email_hash=hash_email(email),
                ip_origen=ip,
                exitoso=False,
                fecha=self._ahora(),
            )
        )
        await self._purgar_antiguos()
        await self.db.flush()

    async def registrar_exito(self, email: str) -> None:
        """Limpia los fallos previos del correo y deja constancia del éxito."""
        email_hash = hash_email(email)
        await self.db.execute(
            delete(IntentoLogin).where(
                IntentoLogin.email_hash == email_hash,
                IntentoLogin.exitoso.is_(False),
            )
        )
        self.db.add(
            IntentoLogin(
                email_hash=email_hash,
                ip_origen=None,
                exitoso=True,
                fecha=self._ahora(),
            )
        )
        await self._purgar_antiguos()
        await self.db.flush()

    async def _purgar_antiguos(self) -> None:
        limite = self._ahora() - timedelta(hours=settings.LOGIN_RETENCION_HORAS)
        await self.db.execute(
            delete(IntentoLogin).where(IntentoLogin.fecha < limite)
        )
