"""Pruebas del manejo global de errores y del health check."""

import json
from types import SimpleNamespace

from sqlalchemy.exc import SQLAlchemyError

from backend.main import health, unhandled_exception_handler


class _RequestFake:
    method = "GET"
    url = SimpleNamespace(path="/api/v1/prueba")


class _SesionCaida:
    async def execute(self, *args, **kwargs):
        raise SQLAlchemyError("sin conexión")


async def test_error_no_controlado_no_expone_detalle() -> None:
    respuesta = await unhandled_exception_handler(
        _RequestFake(),
        RuntimeError("detalle-secreto"),
    )

    assert respuesta.status_code == 500
    assert json.loads(respuesta.body) == {"detail": "Error interno del servidor"}
    assert b"detalle-secreto" not in respuesta.body


async def test_health_devuelve_503_si_la_base_falla() -> None:
    respuesta = await health(_SesionCaida())

    assert respuesta.status_code == 503
    assert json.loads(respuesta.body)["database"] == "unavailable"
