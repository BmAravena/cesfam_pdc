"""Recuperación de contraseña con tokens de un solo uso."""

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.v1.schemas.auditoria_log import AuditoriaLogCreate
from backend.core.config import settings
from backend.core.email import enviar_correo_recuperacion
from backend.core.password_reset import generar_token_reset, hash_token_reset
from backend.core.security import hash_password
from backend.db.models.password_reset_token import PasswordResetToken
from backend.db.models.usuario import Usuario
from backend.db.repositories.password_reset_token_repo import (
    PasswordResetTokenRepository,
)
from backend.db.repositories.usuario_repo import UsuarioRepository
from backend.services.auditoria_log_service import AuditoriaLogService
from backend.services.exceptions import BusinessRuleError

logger = logging.getLogger(__name__)

_MENSAJE_TOKEN_INVALIDO = (
    "El enlace de recuperación no es válido o expiró. "
    "Solicita uno nuevo."
)


class PasswordResetService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.tokens = PasswordResetTokenRepository(db)
        self.usuarios = UsuarioRepository(db)
        self.auditoria = AuditoriaLogService(db)

    async def solicitar(
        self,
        email: str,
        ip: str | None = None,
    ) -> None:
        """Genera un token y envía el enlace.

        No revela si el correo existe: si no hay usuario activo, retorna sin
        hacer nada y el endpoint responde igual.
        """
        usuario = await self.usuarios.get_by_email(email)
        if usuario is None or not usuario.activo:
            return

        ahora = datetime.now(timezone.utc)
        ultimo = await self.tokens.get_latest_by_usuario(usuario.id_usuario)
        if ultimo is not None and (
            ahora - ultimo.created_at
            < timedelta(seconds=settings.PASSWORD_RESET_COOLDOWN_SECONDS)
        ):
            return

        # Un pedido nuevo invalida los enlaces anteriores.
        await self.tokens.invalidar_pendientes(usuario.id_usuario, ahora)

        token = generar_token_reset()
        await self.tokens.create(
            PasswordResetToken(
                id_usuario=usuario.id_usuario,
                token_hash=hash_token_reset(token),
                expires_at=ahora
                + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES),
                created_at=ahora,
                ip_origen=ip,
            )
        )

        await self.auditoria.registrar(
            AuditoriaLogCreate(
                id_usuario=usuario.id_usuario,
                id_establecimiento=usuario.id_establecimiento,
                accion=(
                    f"SOLICITUD_RECUPERACION_PASSWORD "
                    f"usuario={usuario.id_usuario}"
                ),
                ip_origen=ip,
            )
        )

        try:
            await enviar_correo_recuperacion(usuario.email, usuario.nombre, token)
        except Exception:
            # No se filtra al cliente si el proveedor de correo falla.
            logger.exception(
                "No se pudo enviar el correo de recuperación a usuario=%s",
                usuario.id_usuario,
            )

    async def restablecer(
        self,
        token: str,
        password: str,
        ip: str | None = None,
    ) -> None:
        ahora = datetime.now(timezone.utc)
        fila = await self.tokens.get_valid_by_hash(
            hash_token_reset(token),
            ahora,
        )
        if fila is None:
            raise BusinessRuleError(_MENSAJE_TOKEN_INVALIDO)

        usuario = await self.db.get(Usuario, fila.id_usuario)
        if usuario is None or not usuario.activo:
            raise BusinessRuleError(_MENSAJE_TOKEN_INVALIDO)

        usuario.password_hash = hash_password(password)
        # Invalida los JWT emitidos antes del cambio de contraseña.
        usuario.token_version += 1
        await self.tokens.invalidar_pendientes(usuario.id_usuario, ahora)

        await self.auditoria.registrar(
            AuditoriaLogCreate(
                id_usuario=usuario.id_usuario,
                id_establecimiento=usuario.id_establecimiento,
                accion=(
                    f"RESET_PASSWORD usuario={usuario.id_usuario}"
                ),
                ip_origen=ip,
            )
        )
