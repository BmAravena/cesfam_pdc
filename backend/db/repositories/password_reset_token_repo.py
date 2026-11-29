"""Repositorio de tokens de recuperación de contraseña."""

from datetime import datetime

from sqlalchemy import select

from backend.db.models.password_reset_token import PasswordResetToken
from backend.db.repositories.base import BaseRepository


class PasswordResetTokenRepository(BaseRepository[PasswordResetToken]):
    model = PasswordResetToken

    async def get_latest_by_usuario(
        self,
        id_usuario: int,
    ) -> PasswordResetToken | None:
        query = (
            select(PasswordResetToken)
            .where(PasswordResetToken.id_usuario == id_usuario)
            .order_by(PasswordResetToken.created_at.desc())
            .limit(1)
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def get_valid_by_hash(
        self,
        token_hash: str,
        ahora: datetime,
    ) -> PasswordResetToken | None:
        query = (
            select(PasswordResetToken)
            .where(
                PasswordResetToken.token_hash == token_hash,
                PasswordResetToken.used_at.is_(None),
                PasswordResetToken.expires_at > ahora,
            )
            .limit(1)
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def invalidar_pendientes(
        self,
        id_usuario: int,
        ahora: datetime,
    ) -> None:
        """Marca como usados los tokens aún vigentes (un solo uso por pedido)."""
        query = select(PasswordResetToken).where(
            PasswordResetToken.id_usuario == id_usuario,
            PasswordResetToken.used_at.is_(None),
        )
        result = await self.db.execute(query)
        for token in result.scalars().all():
            token.used_at = ahora
