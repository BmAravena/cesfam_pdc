"""Simula una caída de la base y verifica la respuesta 503 de la API."""

from sqlalchemy.exc import OperationalError

from backend.db.session import get_db
from backend.main import app


class _SesionCaida:
    async def execute(self, *args, **kwargs):
        raise OperationalError(
            "SELECT 1",
            {},
            Exception("base no disponible"),
        )


async def _get_db_caida():
    yield _SesionCaida()


async def test_endpoint_devuelve_503_si_la_base_cae(client) -> None:
    override_original = app.dependency_overrides[get_db]
    app.dependency_overrides[get_db] = _get_db_caida

    try:
        respuesta = await client.get("/api/v1/establecimientos")
    finally:
        app.dependency_overrides[get_db] = override_original

    assert respuesta.status_code == 503
    assert int(respuesta.headers["Retry-After"]) > 0
    assert "temporalmente" in respuesta.json()["detail"]
