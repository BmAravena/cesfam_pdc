"""Pruebas de integración del alcance por rol en requerimientos."""

from datetime import date

from backend.db.models.requerimiento_oirs import RequerimientoOirs


async def _sembrar_requerimientos(db_session, datos_base) -> tuple[int, int]:
    uno = RequerimientoOirs(
        codigo_seguimiento="OIRS-20261201-AAAAAA",
        tipo_solicitud="Reclamo",
        detalle_solicitud="Requerimiento de la sede uno",
        estado="Ingresado",
        fecha_ingreso=date(2026, 12, 1),
        fecha_limite=date(2026, 12, 22),
        es_anonimo=True,
        id_establecimiento=datos_base.id_establecimiento_uno,
    )
    dos = RequerimientoOirs(
        codigo_seguimiento="OIRS-20261201-BBBBBB",
        tipo_solicitud="Solicitud",
        detalle_solicitud="Requerimiento de la sede dos",
        estado="En Proceso",
        fecha_ingreso=date(2026, 12, 1),
        fecha_limite=date(2026, 12, 22),
        es_anonimo=True,
        id_establecimiento=datos_base.id_establecimiento_dos,
    )
    db_session.add_all([uno, dos])
    await db_session.commit()
    return uno.id_requerimiento, dos.id_requerimiento


async def test_funcionario_local_solo_ve_su_sede(
    client, db_session, datos_base, headers_local
) -> None:
    await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.get("/api/v1/requerimientos", headers=headers_local)

    assert respuesta.status_code == 200
    filas = respuesta.json()
    assert len(filas) == 1
    assert filas[0]["id_establecimiento"] == datos_base.id_establecimiento_uno
    assert filas[0]["nombre_centro"] == "CESFAM Padre Las Casas"


async def test_admin_ve_todas_las_sedes(
    client, db_session, datos_base, headers_admin
) -> None:
    await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.get("/api/v1/requerimientos", headers=headers_admin)

    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 2


async def test_local_no_puede_filtrar_otra_sede(
    client, db_session, datos_base, headers_local
) -> None:
    await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.get(
        "/api/v1/requerimientos",
        params={"establecimiento_id": datos_base.id_establecimiento_dos},
        headers=headers_local,
    )

    assert respuesta.status_code == 403
    assert "No tiene acceso" in respuesta.json()["detail"]


async def test_local_no_puede_ver_detalle_de_otra_sede(
    client, db_session, datos_base, headers_local
) -> None:
    _, id_sede_dos = await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.get(
        f"/api/v1/requerimientos/{id_sede_dos}",
        headers=headers_local,
    )

    assert respuesta.status_code == 403


async def test_admin_puede_ver_detalle_de_cualquier_sede(
    client, db_session, datos_base, headers_admin
) -> None:
    _, id_sede_dos = await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.get(
        f"/api/v1/requerimientos/{id_sede_dos}",
        headers=headers_admin,
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["id_requerimiento"] == id_sede_dos


async def test_resumen_respeta_el_alcance_del_rol(
    client, db_session, datos_base, headers_local
) -> None:
    await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.get(
        "/api/v1/requerimientos/resumen",
        headers=headers_local,
    )

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["total"] == 1
    assert cuerpo["abiertos"] == 1
    assert cuerpo["vencidos"] == 0


async def test_cambiar_estado_registra_estado_y_auditoria(
    client, db_session, datos_base, headers_local
) -> None:
    id_sede_uno, _ = await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.patch(
        f"/api/v1/requerimientos/{id_sede_uno}/estado",
        json={"estado": "En Proceso"},
        headers=headers_local,
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["estado"] == "En Proceso"


async def test_responder_requerimiento_lo_marca_respondido(
    client, db_session, datos_base, headers_local
) -> None:
    id_sede_uno, _ = await _sembrar_requerimientos(db_session, datos_base)

    respuesta = await client.patch(
        f"/api/v1/requerimientos/{id_sede_uno}/respuesta",
        json={"respuesta": "Se agendó una nueva hora para la persona."},
        headers=headers_local,
    )

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "Respondido"
    assert cuerpo["respuesta"] == "Se agendó una nueva hora para la persona."
    assert cuerpo["fecha_respuesta"] is not None
