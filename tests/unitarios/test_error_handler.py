"""Pruebas del manejo global de errores y del health check."""

import json
from types import SimpleNamespace

from sqlalchemy.exc import (
    InternalError,
    OperationalError,
    ProgrammingError,
    SQLAlchemyError,
)

from backend.main import (
    health,
    sqlalchemy_error_handler,
    unhandled_exception_handler,
)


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


async def test_error_de_conexion_devuelve_503() -> None:
    error = OperationalError(
        "SELECT 1",
        {},
        Exception("base no disponible"),
    )

    respuesta = await sqlalchemy_error_handler(_RequestFake(), error)

    assert respuesta.status_code == 503
    assert int(respuesta.headers["Retry-After"]) > 0
    assert json.loads(respuesta.body) == {
        "detail": (
            "El servicio no está disponible temporalmente. "
            "Intente nuevamente en unos minutos."
        )
    }


async def test_error_de_base_no_connection_devuelve_500() -> None:
    respuesta = await sqlalchemy_error_handler(
        _RequestFake(),
        SQLAlchemyError("error de datos"),
    )

    assert respuesta.status_code == 500
    assert json.loads(respuesta.body) == {"detail": "Error interno del servidor"}


async def test_error_de_supabase_pausado_devuelve_503() -> None:
    # Supabase pausado responde con InternalServerError y ENOTFOUND en el
    # mensaje, no con un OperationalError de conexión.
    error = InternalError(
        "SELECT 1",
        {},
        Exception(
            "(ENOTFOUND) tenant/user postgres.axepivvlsvbkrxllujxg not found"
        ),
    )

    respuesta = await sqlalchemy_error_handler(_RequestFake(), error)

    assert respuesta.status_code == 503
    assert int(respuesta.headers["Retry-After"]) > 0


async def test_error_de_esquema_no_se_confunde_con_caida() -> None:
    error = ProgrammingError(
        "SELECT 1 FROM intento_login",
        {},
        Exception('relation "intento_login" does not exist'),
    )

    respuesta = await sqlalchemy_error_handler(_RequestFake(), error)

    assert respuesta.status_code == 500
