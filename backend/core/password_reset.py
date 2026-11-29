"""Generación y hashing de tokens de recuperación de contraseña."""

import hashlib
import secrets


def generar_token_reset() -> str:
    """Token aleatorio apto para un enlace (no se guarda en claro)."""
    return secrets.token_urlsafe(32)


def hash_token_reset(token: str) -> str:
    """SHA-256 del token. Es lo único que se persiste en la base."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
