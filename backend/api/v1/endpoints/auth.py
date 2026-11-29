"""Autenticación, perfil y recuperación de contraseña."""

import ipaddress
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.v1.schemas.auth import (
    PasswordForgotRequest,
    PasswordResetRequest,
)
from backend.api.v1.schemas.token import Token
from backend.core.security import create_access_token
from backend.db.session import get_db
from backend.services.password_reset_service import PasswordResetService
from backend.services.usuario_service import UsuarioService

router = APIRouter(tags=["autenticación"])


def _ip_cliente(request: Request) -> str | None:
    if request.client is None:
        return None
    try:
        return str(ipaddress.ip_address(request.client.host))
    except ValueError:
        return None


@router.post("/auth/login", response_model=Token, summary="Iniciar sesión")
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Token:
    """Valida las credenciales y entrega un JWT con el contexto del usuario.

    El token incluye `id_usuario`, `id_rol`, `rol`, `id_establecimiento` y
    `token_version` para que la autorización multi-sede no dependa de
    consultas extra y para invalidar sesiones al cambiar la contraseña.
    """
    usuario = await UsuarioService(db).authenticate(
        form_data.username, form_data.password
    )
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        {
            "sub": str(usuario.id_usuario),
            "id_usuario": usuario.id_usuario,
            "id_rol": usuario.id_rol,
            "id_establecimiento": usuario.id_establecimiento,
            "rol": usuario.rol.nombre_rol,
            "token_version": usuario.token_version,
        }
    )
    return Token(access_token=access_token)


@router.post(
    "/auth/forgot-password",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Solicitar enlace de recuperación de contraseña",
)
async def forgot_password(
    data: PasswordForgotRequest,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict[str, str]:
    """Genera el token y envía el enlace si el correo está registrado.

    La respuesta es siempre la misma para no revelar qué correos existen.
    """
    await PasswordResetService(db).solicitar(
        str(data.email),
        _ip_cliente(request),
    )
    return {
        "detail": (
            "Si el correo está registrado, recibirás un enlace para "
            "restablecer tu contraseña."
        )
    }


@router.post(
    "/auth/reset-password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Restablecer contraseña con un token",
)
async def reset_password(
    data: PasswordResetRequest,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    await PasswordResetService(db).restablecer(
        data.token,
        data.password,
        _ip_cliente(request),
    )
