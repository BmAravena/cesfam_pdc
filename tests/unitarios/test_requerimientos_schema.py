"""Pruebas unitarias de los schemas de requerimientos OIRS."""

from datetime import date

import pytest
from pydantic import ValidationError

from backend.api.v1.schemas.requerimiento_oirs import (
    RequerimientoOirsCreate,
    RequerimientoOirsCreatePublico,
)


def _publico(**overrides: object) -> RequerimientoOirsCreatePublico:
    datos: dict[str, object] = {
        "tipo_solicitud": "Reclamo",
        "detalle_solicitud": "No fui atendido en el horario indicado.",
        "es_anonimo": False,
        "id_establecimiento": 1,
        "nombre_solicitante": "Ana Pérez",
        "contacto_solicitante": "ana@correo.cl",
    }
    datos.update(overrides)
    return RequerimientoOirsCreatePublico(**datos)


def test_ingreso_no_anonimo_exige_nombre_y_contacto() -> None:
    with pytest.raises(ValidationError) as excinfo:
        _publico(nombre_solicitante="   ")

    assert "nombre es obligatorio" in str(excinfo.value)

    with pytest.raises(ValidationError) as excinfo:
        _publico(contacto_solicitante="")

    assert "correo o teléfono es obligatorio" in str(excinfo.value)


def test_ingreso_no_anonimo_rechaza_contacto_invalido() -> None:
    with pytest.raises(ValidationError) as excinfo:
        _publico(contacto_solicitante="hola")

    assert "correo válido o un teléfono" in str(excinfo.value)


def test_ingreso_no_anonimo_normaliza_espacios() -> None:
    data = _publico(
        nombre_solicitante="  Ana Pérez  ",
        contacto_solicitante="  +56 9 1234 5678  ",
    )

    assert data.nombre_solicitante == "Ana Pérez"
    assert data.contacto_solicitante == "+56 9 1234 5678"


def test_ingreso_anonimo_descarta_datos_de_contacto() -> None:
    data = _publico(
        es_anonimo=True,
        nombre_solicitante="No debería guardarse",
        contacto_solicitante="no@deberia.cl",
    )

    assert data.es_anonimo is True
    assert data.nombre_solicitante is None
    assert data.contacto_solicitante is None


def test_rechaza_tipo_vacio_y_establecimiento_invalido() -> None:
    with pytest.raises(ValidationError):
        _publico(tipo_solicitud="")

    with pytest.raises(ValidationError):
        _publico(id_establecimiento=0)


def test_create_valida_orden_de_fechas() -> None:
    with pytest.raises(ValidationError) as excinfo:
        RequerimientoOirsCreate(
            tipo_solicitud="Solicitud",
            detalle_solicitud="Detalle válido",
            id_establecimiento=1,
            fecha_ingreso=date(2026, 12, 10),
            fecha_limite=date(2026, 12, 1),
        )

    assert "fecha_limite no puede ser anterior" in str(excinfo.value)


def test_create_permite_fechas_validas() -> None:
    data = RequerimientoOirsCreate(
        tipo_solicitud="Solicitud",
        detalle_solicitud="Detalle válido",
        id_establecimiento=1,
        fecha_ingreso=date(2026, 12, 1),
        fecha_limite=date(2026, 12, 22),
    )

    assert data.fecha_ingreso == date(2026, 12, 1)
    assert data.fecha_limite == date(2026, 12, 22)
