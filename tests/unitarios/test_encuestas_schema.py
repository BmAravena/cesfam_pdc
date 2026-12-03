"""Pruebas unitarias del schema de la encuesta de satisfacción."""

import pytest
from pydantic import ValidationError

from backend.api.v1.schemas.encuesta_satisfaccion import (
    EncuestaSatisfaccionCreate,
)
from backend.core.encuestas import DIMENSIONES_ENCUESTA, MAX_COMENTARIO


def _respuestas(**overrides: object) -> dict[str, object]:
    datos: dict[str, object] = {dimension: 3 for dimension in DIMENSIONES_ENCUESTA}
    datos.update(overrides)
    return datos


def _crear(**overrides: object) -> EncuestaSatisfaccionCreate:
    return EncuestaSatisfaccionCreate(
        id_establecimiento=1,
        datos_documento=_respuestas(**overrides),
    )


def test_acepta_encuesta_completa_y_convierte_valores_a_entero() -> None:
    encuesta = EncuestaSatisfaccionCreate(
        id_establecimiento=1,
        datos_documento={
            "calidad_atencion": 5,
            "tiempo_espera": 4.0,
            "trato_personal": 3,
            "presentacion_limpieza": 2,
            "claridad_indicaciones": 1,
        },
    )

    assert encuesta.datos_documento == {
        "calidad_atencion": 5,
        "tiempo_espera": 4,
        "trato_personal": 3,
        "presentacion_limpieza": 2,
        "claridad_indicaciones": 1,
    }


def test_limpia_comentario_y_lo_elimina_si_queda_vacio() -> None:
    con_texto = _crear(comentario="  Muy buena atención  ")
    sin_texto = _crear(comentario="   ")

    assert con_texto.datos_documento["comentario"] == "Muy buena atención"
    assert "comentario" not in sin_texto.datos_documento


def test_comentario_nulo_se_elimina() -> None:
    encuesta = _crear(comentario=None)

    assert "comentario" not in encuesta.datos_documento


def test_rechaza_encuesta_vacia() -> None:
    with pytest.raises(ValidationError):
        EncuestaSatisfaccionCreate(id_establecimiento=1, datos_documento={})


def test_rechaza_dimension_faltante() -> None:
    datos = _respuestas()
    datos.pop("tiempo_espera")

    with pytest.raises(ValidationError) as excinfo:
        EncuestaSatisfaccionCreate(id_establecimiento=1, datos_documento=datos)

    assert "Falta responder" in str(excinfo.value)


def test_rechaza_campos_desconocidos() -> None:
    with pytest.raises(ValidationError) as excinfo:
        _crear(comentario_interno="no permitido")

    assert "campos no reconocidos" in str(excinfo.value)


@pytest.mark.parametrize("valor", [0, 6, -1, 3.5, True, "3", None])
def test_rechaza_valores_fuera_de_escala(valor: object) -> None:
    with pytest.raises(ValidationError):
        _crear(tiempo_espera=valor)


def test_rechaza_comentario_muy_largo() -> None:
    with pytest.raises(ValidationError) as excinfo:
        _crear(comentario="x" * (MAX_COMENTARIO + 1))

    assert str(MAX_COMENTARIO) in str(excinfo.value)


def test_rechaza_comentario_que_no_es_texto() -> None:
    with pytest.raises(ValidationError):
        _crear(comentario=123)


def test_rechaza_establecimiento_no_positivo() -> None:
    with pytest.raises(ValidationError):
        EncuestaSatisfaccionCreate(
            id_establecimiento=0,
            datos_documento=_respuestas(),
        )
