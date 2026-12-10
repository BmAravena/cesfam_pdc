"""Verifica que auditoria_log sea append-only también a nivel de base."""

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from backend.db.repositories.auditoria_log_repo import AuditoriaLogRepository


async def _insertar_log(db_session) -> None:
    await db_session.execute(
        text("INSERT INTO auditoria_log (accion) VALUES ('PRUEBA_APPEND_ONLY')")
    )
    await db_session.commit()


async def test_la_base_rechaza_update(db_session) -> None:
    await _insertar_log(db_session)

    with pytest.raises(DBAPIError):
        await db_session.execute(
            text("UPDATE auditoria_log SET accion = 'MODIFICADA'")
        )
        await db_session.commit()

    await db_session.rollback()


async def test_la_base_rechaza_delete(db_session) -> None:
    await _insertar_log(db_session)

    with pytest.raises(DBAPIError):
        await db_session.execute(text("DELETE FROM auditoria_log"))
        await db_session.commit()

    await db_session.rollback()


async def test_el_repositorio_bloquea_update_y_delete(db_session) -> None:
    repo = AuditoriaLogRepository(db_session)

    with pytest.raises(PermissionError):
        await repo.update(None)  # type: ignore[arg-type]

    with pytest.raises(PermissionError):
        await repo.delete(None)  # type: ignore[arg-type]
