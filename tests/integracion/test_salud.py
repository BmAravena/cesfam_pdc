"""Pruebas de integración de los endpoints básicos de salud."""


async def test_health_responde_ok(client) -> None:
    respuesta = await client.get("/health")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["status"] == "ok"
    assert cuerpo["database"] == "ok"


async def test_raiz_entrega_nombre_y_version(client) -> None:
    respuesta = await client.get("/")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["nombre"] == "Cesfam PDC API"
    assert cuerpo["version"] == "1.0.0"


async def test_documentacion_openapi_disponible(client) -> None:
    respuesta = await client.get("/api/v1/openapi.json")

    assert respuesta.status_code == 200
    assert "paths" in respuesta.json()
