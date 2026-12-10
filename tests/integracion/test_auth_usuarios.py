"""Pruebas de integración de autenticación y gestión de usuarios."""

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

from sqlalchemy import select

from backend.core.config import settings
from backend.core.password_reset import hash_token_reset
from backend.db.models.password_reset_token import PasswordResetToken
from backend.db.models.usuario import Usuario
from backend.services import usuario_service as modulo_usuario

PASSWORD_PRUEBA = "ClaveSegura1!"


async def test_login_entrega_token_y_perfil(client, datos_base) -> None:
    login = await client.post(
        "/api/v1/auth/login",
        data={"username": datos_base.email_admin, "password": PASSWORD_PRUEBA},
    )

    assert login.status_code == 200, login.text
    token = login.json()["access_token"]
    assert login.json()["token_type"] == "bearer"

    perfil = await client.get(
        "/api/v1/usuarios/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert perfil.status_code == 200
    cuerpo = perfil.json()
    assert cuerpo["email"] == datos_base.email_admin
    assert "password_hash" not in cuerpo


async def test_login_con_password_incorrecta(client, datos_base) -> None:
    respuesta = await client.post(
        "/api/v1/auth/login",
        data={"username": datos_base.email_admin, "password": "Incorrecta1!"},
    )

    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Credenciales inválidas"


async def test_login_bloquea_tras_intentos_fallidos(client, datos_base) -> None:
    for _ in range(settings.LOGIN_MAX_INTENTOS_EMAIL):
        intento = await client.post(
            "/api/v1/auth/login",
            data={
                "username": datos_base.email_admin,
                "password": "Incorrecta1!",
            },
        )
        assert intento.status_code == 401

    bloqueado = await client.post(
        "/api/v1/auth/login",
        data={
            "username": datos_base.email_admin,
            "password": PASSWORD_PRUEBA,
        },
    )

    assert bloqueado.status_code == 429
    assert int(bloqueado.headers["Retry-After"]) > 0


async def test_login_exitoso_limpia_los_fallos(client, datos_base) -> None:
    for _ in range(settings.LOGIN_MAX_INTENTOS_EMAIL - 1):
        intento = await client.post(
            "/api/v1/auth/login",
            data={
                "username": datos_base.email_admin,
                "password": "Incorrecta1!",
            },
        )
        assert intento.status_code == 401

    correcto = await client.post(
        "/api/v1/auth/login",
        data={
            "username": datos_base.email_admin,
            "password": PASSWORD_PRUEBA,
        },
    )
    assert correcto.status_code == 200

    # Los fallos anteriores se limpiaron: un nuevo fallo no bloquea aún.
    nuevo_fallo = await client.post(
        "/api/v1/auth/login",
        data={
            "username": datos_base.email_admin,
            "password": "Incorrecta1!",
        },
    )
    assert nuevo_fallo.status_code == 401


async def test_login_de_usuario_inactivo_falla(
    client, db_session, datos_base
) -> None:
    usuario = await db_session.scalar(
        select(Usuario).where(Usuario.email == datos_base.email_local)
    )
    assert usuario is not None
    usuario.activo = False
    await db_session.commit()

    respuesta = await client.post(
        "/api/v1/auth/login",
        data={"username": datos_base.email_local, "password": PASSWORD_PRUEBA},
    )

    assert respuesta.status_code == 401


async def test_endpoint_protegido_sin_token_devuelve_401(client) -> None:
    respuesta = await client.get("/api/v1/usuarios")

    assert respuesta.status_code == 401


async def test_funcionario_local_no_puede_listar_usuarios(
    client, headers_local
) -> None:
    respuesta = await client.get("/api/v1/usuarios", headers=headers_local)

    assert respuesta.status_code == 403


async def test_admin_lista_usuarios(client, headers_admin, datos_base) -> None:
    respuesta = await client.get("/api/v1/usuarios", headers=headers_admin)

    assert respuesta.status_code == 200
    emails = {usuario["email"] for usuario in respuesta.json()}
    assert emails == {
        datos_base.email_admin,
        datos_base.email_comunal,
        datos_base.email_local,
    }


async def test_admin_crea_usuario(
    client, db_session, headers_admin, datos_base, monkeypatch
) -> None:
    monkeypatch.setattr(
        modulo_usuario,
        "verificar_dominio_correo",
        AsyncMock(return_value=None),
    )

    respuesta = await client.post(
        "/api/v1/usuarios",
        json={
            "rut": "1000005-K",
            "nombre": "Nuevo Funcionario",
            "email": "nuevo.funcionario@example.com",
            "password": PASSWORD_PRUEBA,
            "id_rol": datos_base.id_rol_local,
            "id_establecimiento": datos_base.id_establecimiento_uno,
        },
        headers=headers_admin,
    )

    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["email"] == "nuevo.funcionario@example.com"
    assert cuerpo["activo"] is True
    assert "password_hash" not in cuerpo

    guardado = await db_session.scalar(
        select(Usuario).where(Usuario.email == "nuevo.funcionario@example.com")
    )
    assert guardado is not None
    assert guardado.password_hash != PASSWORD_PRUEBA


async def test_admin_no_puede_desactivarse_a_si_mismo(
    client, db_session, headers_admin, datos_base
) -> None:
    admin = await db_session.scalar(
        select(Usuario).where(Usuario.email == datos_base.email_admin)
    )
    assert admin is not None

    respuesta = await client.patch(
        f"/api/v1/usuarios/{admin.id_usuario}",
        json={"activo": False},
        headers=headers_admin,
    )

    assert respuesta.status_code == 400
    assert "propio usuario" in respuesta.json()["detail"]


async def test_reset_password_con_token_valido(
    client, db_session, datos_base
) -> None:
    usuario = await db_session.scalar(
        select(Usuario).where(Usuario.email == datos_base.email_local)
    )
    assert usuario is not None

    token = "token-de-prueba-reset-1234567890"
    db_session.add(
        PasswordResetToken(
            id_usuario=usuario.id_usuario,
            token_hash=hash_token_reset(token),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
            created_at=datetime.now(timezone.utc),
        )
    )
    await db_session.commit()

    respuesta = await client.post(
        "/api/v1/auth/reset-password",
        json={"token": token, "password": "NuevaClave1!"},
    )

    assert respuesta.status_code == 204, respuesta.text

    login = await client.post(
        "/api/v1/auth/login",
        data={"username": datos_base.email_local, "password": "NuevaClave1!"},
    )
    assert login.status_code == 200


async def test_reset_password_con_token_invalido(client) -> None:
    respuesta = await client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": "token-que-no-existe-1234567890",
            "password": "NuevaClave1!",
        },
    )

    assert respuesta.status_code == 400
    assert "no es válido o expiró" in respuesta.json()["detail"]
