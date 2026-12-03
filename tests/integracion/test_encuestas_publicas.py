"""Pruebas de integración del ingreso público de encuestas de satisfacción."""

from sqlalchemy import select

from backend.core.encuestas import DIMENSIONES_ENCUESTA
from backend.db.models.encuesta_satisfaccion import EncuestaSatisfaccion


def _respuestas(**overrides: object) -> dict[str, object]:
    datos: dict[str, object] = {dimension: 4 for dimension in DIMENSIONES_ENCUESTA}
    datos.update(overrides)
    return datos


async def test_registrar_encuesta_valida(
    client, db_session, datos_base
) -> None:
    respuesta = await client.post(
        "/api/v1/encuestas",
        json={
            "id_establecimiento": datos_base.id_establecimiento_uno,
            "datos_documento": _respuestas(comentario="  Excelente atención  "),
        },
    )

    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["id_establecimiento"] == datos_base.id_establecimiento_uno
    assert cuerpo["datos_documento"]["comentario"] == "Excelente atención"
    assert cuerpo["id_encuesta"] > 0

    guardada = await db_session.scalar(
        select(EncuestaSatisfaccion).where(
            EncuestaSatisfaccion.id_encuesta == cuerpo["id_encuesta"]
        )
    )
    assert guardada is not None
    assert guardada.datos_documento["calidad_atencion"] == 4


async def test_encuesta_sin_comentario_no_guarda_la_clave(
    client, db_session, datos_base
) -> None:
    respuesta = await client.post(
        "/api/v1/encuestas",
        json={
            "id_establecimiento": datos_base.id_establecimiento_uno,
            "datos_documento": _respuestas(comentario="   "),
        },
    )

    assert respuesta.status_code == 201, respuesta.text
    assert "comentario" not in respuesta.json()["datos_documento"]


async def test_rechaza_dimension_faltante(client, datos_base) -> None:
    datos = _respuestas()
    datos.pop("tiempo_espera")

    respuesta = await client.post(
        "/api/v1/encuestas",
        json={
            "id_establecimiento": datos_base.id_establecimiento_uno,
            "datos_documento": datos,
        },
    )

    assert respuesta.status_code == 422
    assert "Falta responder" in respuesta.text


async def test_rechaza_valor_fuera_de_escala(client, datos_base) -> None:
    respuesta = await client.post(
        "/api/v1/encuestas",
        json={
            "id_establecimiento": datos_base.id_establecimiento_uno,
            "datos_documento": _respuestas(trato_personal=9),
        },
    )

    assert respuesta.status_code == 422
    assert "entre 1 y 5" in respuesta.text


async def test_rechaza_campo_desconocido(client, datos_base) -> None:
    respuesta = await client.post(
        "/api/v1/encuestas",
        json={
            "id_establecimiento": datos_base.id_establecimiento_uno,
            "datos_documento": _respuestas(rut="12345678-5"),
        },
    )

    assert respuesta.status_code == 422
    assert "campos no reconocidos" in respuesta.text


async def test_rechaza_establecimiento_inexistente(client, datos_base) -> None:
    respuesta = await client.post(
        "/api/v1/encuestas",
        json={
            "id_establecimiento": 999_999,
            "datos_documento": _respuestas(),
        },
    )

    assert respuesta.status_code == 404
    assert "Establecimiento" in respuesta.json()["detail"]
