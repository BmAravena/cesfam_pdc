"""Pruebas de integración del ingreso y seguimiento público de requerimientos."""

import re
from datetime import date

from sqlalchemy import select

from backend.db.models.requerimiento_oirs import RequerimientoOirs

CODIGO_VALIDO = re.compile(r"^OIRS-\d{8}-[0-9A-F]{6}$")


def _payload(id_establecimiento: int, **overrides: object) -> dict[str, object]:
    datos: dict[str, object] = {
        "tipo_solicitud": "Reclamo",
        "detalle_solicitud": "No fui atendido en el horario que me indicaron.",
        "es_anonimo": True,
        "id_establecimiento": id_establecimiento,
    }
    datos.update(overrides)
    return datos


async def test_ingresar_requerimiento_anonimo(
    client, db_session, datos_base
) -> None:
    respuesta = await client.post(
        "/api/v1/requerimientos",
        json=_payload(datos_base.id_establecimiento_uno),
    )

    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert CODIGO_VALIDO.fullmatch(cuerpo["codigo_seguimiento"])
    assert cuerpo["estado"] == "Ingresado"
    assert cuerpo["es_anonimo"] is True
    assert cuerpo["respuesta"] is None
    assert date.fromisoformat(cuerpo["fecha_limite"]) > date.fromisoformat(
        cuerpo["fecha_ingreso"]
    )

    guardado = await db_session.scalar(
        select(RequerimientoOirs).where(
            RequerimientoOirs.codigo_seguimiento
            == cuerpo["codigo_seguimiento"]
        )
    )
    assert guardado is not None
    assert guardado.es_anonimo is True
    assert "Solicitante:" not in guardado.detalle_solicitud
    assert guardado.detalle_solicitud == (
        "No fui atendido en el horario que me indicaron."
    )


async def test_ingresar_requerimiento_no_anonimo_guarda_contacto(
    client, db_session, datos_base
) -> None:
    respuesta = await client.post(
        "/api/v1/requerimientos",
        json=_payload(
            datos_base.id_establecimiento_uno,
            es_anonimo=False,
            nombre_solicitante="  Ana Pérez  ",
            contacto_solicitante="  +56 9 1234 5678  ",
        ),
    )

    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["es_anonimo"] is False

    guardado = await db_session.scalar(
        select(RequerimientoOirs).where(
            RequerimientoOirs.codigo_seguimiento
            == cuerpo["codigo_seguimiento"]
        )
    )
    assert guardado is not None
    assert guardado.detalle_solicitud.startswith(
        "Solicitante: Ana Pérez\nContacto: +56 9 1234 5678\n\n"
    )


async def test_ingreso_anonimo_ignora_contacto_enviado(
    client, db_session, datos_base
) -> None:
    respuesta = await client.post(
        "/api/v1/requerimientos",
        json=_payload(
            datos_base.id_establecimiento_uno,
            nombre_solicitante="No guardar",
            contacto_solicitante="no@guardar.cl",
        ),
    )

    assert respuesta.status_code == 201, respuesta.text
    codigo = respuesta.json()["codigo_seguimiento"]
    guardado = await db_session.scalar(
        select(RequerimientoOirs).where(
            RequerimientoOirs.codigo_seguimiento == codigo
        )
    )
    assert guardado is not None
    assert "Contacto:" not in guardado.detalle_solicitud
    assert "No guardar" not in guardado.detalle_solicitud


async def test_rechaza_ingreso_no_anonimo_sin_contacto(
    client, datos_base
) -> None:
    respuesta = await client.post(
        "/api/v1/requerimientos",
        json=_payload(
            datos_base.id_establecimiento_uno,
            es_anonimo=False,
            nombre_solicitante="Ana Pérez",
        ),
    )

    assert respuesta.status_code == 422


async def test_rechaza_contacto_invalido(client, datos_base) -> None:
    respuesta = await client.post(
        "/api/v1/requerimientos",
        json=_payload(
            datos_base.id_establecimiento_uno,
            es_anonimo=False,
            nombre_solicitante="Ana Pérez",
            contacto_solicitante="hola",
        ),
    )

    assert respuesta.status_code == 422


async def test_rechaza_establecimiento_inexistente(client, datos_base) -> None:
    respuesta = await client.post(
        "/api/v1/requerimientos",
        json=_payload(999_999),
    )

    assert respuesta.status_code == 404
    assert "Establecimiento" in respuesta.json()["detail"]


async def test_seguimiento_publico_no_expone_el_detalle(
    client, datos_base
) -> None:
    creado = await client.post(
        "/api/v1/requerimientos",
        json=_payload(datos_base.id_establecimiento_uno),
    )
    codigo = creado.json()["codigo_seguimiento"]

    respuesta = await client.get(f"/api/v1/requerimientos/seguimiento/{codigo}")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["codigo_seguimiento"] == codigo
    assert cuerpo["estado"] == "Ingresado"
    assert "detalle_solicitud" not in cuerpo
    assert "id_establecimiento" not in cuerpo


async def test_seguimiento_codigo_inexistente_devuelve_404(client) -> None:
    respuesta = await client.get(
        "/api/v1/requerimientos/seguimiento/OIRS-20260101-NOEXISTE"
    )

    assert respuesta.status_code == 404
    assert "no encontrado" in respuesta.json()["detail"]
