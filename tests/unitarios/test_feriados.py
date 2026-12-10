"""Pruebas del calendario de feriados y del cómputo de días hábiles."""

from datetime import date

import pytest

from backend.core.feriados import (
    _domingo_de_pascua,
    es_dia_habil,
    es_feriado,
    feriados_de,
    sumar_dias_habiles,
)


def test_pascua_2026_y_semana_santa() -> None:
    assert _domingo_de_pascua(2026) == date(2026, 4, 5)
    assert es_feriado(date(2026, 4, 3))  # Viernes Santo
    assert es_feriado(date(2026, 4, 4))  # Sábado Santo


@pytest.mark.parametrize(
    "fecha",
    [
        date(2026, 1, 1),   # Año Nuevo
        date(2026, 5, 1),   # Día del Trabajo
        date(2026, 5, 21),  # Glorias Navales
        date(2026, 7, 16),  # Virgen del Carmen
        date(2026, 9, 18),  # Independencia
        date(2026, 9, 19),  # Glorias del Ejército
        date(2026, 12, 25), # Navidad
        date(2026, 6, 21),  # Pueblos Indígenas (2026 cae domingo)
    ],
)
def test_feriados_fijos_2026(fecha: date) -> None:
    assert es_feriado(fecha)


def test_traslado_de_feriados_segun_ley_19668() -> None:
    # 2027: 29 de junio es martes y 12 de octubre es martes.
    assert not es_feriado(date(2027, 6, 29))
    assert es_feriado(date(2027, 6, 28))
    assert not es_feriado(date(2027, 10, 12))
    assert es_feriado(date(2027, 10, 11))


def test_fin_de_semana_no_es_dia_habil() -> None:
    assert not es_dia_habil(date(2026, 1, 3))  # sábado
    assert not es_dia_habil(date(2026, 1, 4))  # domingo
    assert es_dia_habil(date(2026, 1, 5))      # lunes


def test_sumar_dias_habiles_omite_feriados() -> None:
    # Desde el miércoles 1 de abril de 2026:
    # jueves 2 (1), viernes 3 feriado, fin de semana,
    # lunes 6 (2), martes 7 (3).
    assert sumar_dias_habiles(date(2026, 4, 1), 3) == date(2026, 4, 7)


def test_sumar_quince_dias_habiles_con_feriados() -> None:
    inicio = date(2026, 4, 1)
    fin = sumar_dias_habiles(inicio, 15)
    assert es_dia_habil(fin)
    assert fin > inicio
    # Sin feriados serían 21 días corridos; con Viernes y Sábado Santo, 22.
    assert (fin - inicio).days == 22


def test_feriados_de_incluye_todos_los_del_anio() -> None:
    feriados = feriados_de(2026)
    assert date(2026, 4, 3) in feriados
    assert date(2026, 10, 12) in feriados
    assert len(feriados) >= 15
