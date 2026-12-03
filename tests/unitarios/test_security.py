"""Pruebas unitarias de hashing de contraseñas, JWT y autorización por rol.

Las pruebas de `require_roles` no necesitan base de datos: la comprobación
solo usa el rol que ya viene cargado en el usuario autenticado.
"""

from datetime import timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from backend.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    require_roles,
    verify_password,
)


def test_hash_y_verificacion_de_password() -> None:
    hashed = hash_password("ClaveSegura1!")

    assert hashed != "ClaveSegura1!"
    assert verify_password("ClaveSegura1!", hashed) is True
    assert verify_password("OtraClave1!", hashed) is False


def test_verify_password_no_falla_con_hash_invalido() -> None:
    assert verify_password("ClaveSegura1!", "no-es-un-hash") is False


def test_jwt_conserva_el_payload() -> None:
    token = create_access_token(
        {"sub": "42", "rol": "Administrador del Sistema", "token_version": 3}
    )

    payload = decode_access_token(token)

    assert payload["sub"] == "42"
    assert payload["rol"] == "Administrador del Sistema"
    assert payload["token_version"] == 3
    assert "exp" in payload


def test_jwt_expirado_es_rechazado() -> None:
    token = create_access_token({"sub": "1"}, expires_delta=timedelta(seconds=-1))

    with pytest.raises(HTTPException) as excinfo:
        decode_access_token(token)

    assert excinfo.value.status_code == 401


def test_jwt_invalido_es_rechazado() -> None:
    with pytest.raises(HTTPException) as excinfo:
        decode_access_token("token.invalido.aqui")

    assert excinfo.value.status_code == 401


@pytest.mark.asyncio
async def test_require_roles_permite_rol_autorizado() -> None:
    usuario = SimpleNamespace(
        rol=SimpleNamespace(nombre_rol="Administrador del Sistema")
    )
    checker = require_roles("Administrador del Sistema", "Encargado OIRS Comunal")

    assert await checker(usuario) is usuario


@pytest.mark.asyncio
async def test_require_roles_rechaza_rol_no_autorizado() -> None:
    usuario = SimpleNamespace(rol=SimpleNamespace(nombre_rol="Funcionario Local"))
    checker = require_roles("Administrador del Sistema")

    with pytest.raises(HTTPException) as excinfo:
        await checker(usuario)

    assert excinfo.value.status_code == 403
