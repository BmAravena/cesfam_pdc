"""La bitácora de auditoría es exclusiva del Administrador del Sistema."""


async def test_admin_puede_listar_auditoria(client, headers_admin) -> None:
    respuesta = await client.get("/api/v1/auditoria", headers=headers_admin)

    assert respuesta.status_code == 200
    assert isinstance(respuesta.json(), list)


async def test_comunal_no_puede_listar_auditoria(
    client, headers_comunal
) -> None:
    respuesta = await client.get("/api/v1/auditoria", headers=headers_comunal)

    assert respuesta.status_code == 403
    assert "permisos" in respuesta.json()["detail"]


async def test_local_no_puede_listar_auditoria(client, headers_local) -> None:
    respuesta = await client.get("/api/v1/auditoria", headers=headers_local)

    assert respuesta.status_code == 403
    assert "permisos" in respuesta.json()["detail"]
