"""Pruebas de integración del catálogo de establecimientos."""

from sqlalchemy import select

from backend.db.models.establecimiento import Establecimiento


async def test_listar_establecimientos_es_publico(client, datos_base) -> None:
    respuesta = await client.get("/api/v1/establecimientos")

    assert respuesta.status_code == 200
    centros = respuesta.json()
    assert {centro["id_establecimiento"] for centro in centros} == {
        datos_base.id_establecimiento_uno,
        datos_base.id_establecimiento_dos,
    }
    assert {centro["nombre_centro"] for centro in centros} == {
        "CESFAM Padre Las Casas",
        "CECOSF San Antonio",
    }


async def test_crear_establecimiento_requiere_autenticacion(client) -> None:
    respuesta = await client.post(
        "/api/v1/establecimientos",
        json={"nombre_centro": "Nuevo CESFAM", "tipo_centro": "CESFAM"},
    )

    assert respuesta.status_code == 401


async def test_funcionario_local_no_puede_crear_establecimiento(
    client, headers_local
) -> None:
    respuesta = await client.post(
        "/api/v1/establecimientos",
        json={"nombre_centro": "Nuevo CESFAM", "tipo_centro": "CESFAM"},
        headers=headers_local,
    )

    assert respuesta.status_code == 403


async def test_admin_crea_establecimiento(
    client, db_session, headers_admin
) -> None:
    respuesta = await client.post(
        "/api/v1/establecimientos",
        json={
            "nombre_centro": "CESFAM Nuevo",
            "tipo_centro": "CESFAM",
            "direccion": "Pasaje Nuevo 123",
        },
        headers=headers_admin,
    )

    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["nombre_centro"] == "CESFAM Nuevo"
    assert cuerpo["id_establecimiento"] > 0

    creado = await db_session.scalar(
        select(Establecimiento).where(
            Establecimiento.nombre_centro == "CESFAM Nuevo"
        )
    )
    assert creado is not None


async def test_no_permite_nombre_duplicado(
    client, datos_base, headers_admin
) -> None:
    respuesta = await client.post(
        "/api/v1/establecimientos",
        json={
            "nombre_centro": "CESFAM Padre Las Casas",
            "tipo_centro": "CESFAM",
        },
        headers=headers_admin,
    )

    assert respuesta.status_code == 400
    assert "ya existe" in respuesta.json()["detail"]


async def test_no_elimina_establecimiento_con_datos_asociados(
    client, datos_base, headers_admin
) -> None:
    respuesta = await client.delete(
        f"/api/v1/establecimientos/{datos_base.id_establecimiento_uno}",
        headers=headers_admin,
    )

    assert respuesta.status_code == 400
    assert "datos asociados" in respuesta.json()["detail"]
