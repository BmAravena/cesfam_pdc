"""Calendario de feriados nacionales de Chile.

`sumar_dias_habiles` usa este módulo para no contar feriados al calcular el
plazo legal de 15 días hábiles.

Reglas implementadas:
- Feriados fijos de alcance nacional.
- Feriados movibles según la Pascua (Viernes y Sábado Santo).
- Feriados trasladables de la Ley N° 19.668 (29 de junio y 12 de octubre).
- Día Nacional de los Pueblos Indígenas (solsticio de invierno).

Los feriados especiales (elecciones, censos, feriados adicionales) y los
traslados excepcionales se agregan en `FERIADOS_ESPECIALES` y
`FERIADOS_REEMPLAZADOS`. Mantener este archivo al día es parte de la
mantención adaptativa del sistema.
"""

from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

# Feriados nacionales con fecha fija (mes, día).
_FERIADOS_FIJOS: tuple[tuple[int, int], ...] = (
    (1, 1),    # Año Nuevo
    (5, 1),    # Día Nacional del Trabajo
    (5, 21),   # Día de las Glorias Navales
    (7, 16),   # Día de la Virgen del Carmen
    (8, 15),   # Asunción de la Virgen
    (9, 18),   # Independencia Nacional
    (9, 19),   # Día de las Glorias del Ejército
    (10, 31),  # Día de las Iglesias Evangélicas y Protestantes
    (11, 1),   # Día de Todos los Santos
    (12, 8),   # Inmaculada Concepción
    (12, 25),  # Navidad
)

# Feriados que se trasladan al lunes según la Ley N° 19.668.
_FERIADOS_TRASLADABLES: tuple[tuple[int, int], ...] = (
    (6, 29),   # San Pedro y San Pablo
    (10, 12),  # Día del Encuentro de Dos Mundos
)

# Día Nacional de los Pueblos Indígenas: fecha local del solsticio de
# invierno en Chile. Se fija por año porque el solsticio no cae siempre el
# mismo día. Actualizar al planificar cada año.
_PUEBLOS_INDIGENAS: dict[int, date] = {
    2021: date(2021, 6, 21),
    2022: date(2022, 6, 21),
    2023: date(2023, 6, 21),
    2024: date(2024, 6, 20),
    2025: date(2025, 6, 20),
    2026: date(2026, 6, 21),
    2027: date(2027, 6, 21),
    2028: date(2028, 6, 20),
    2029: date(2029, 6, 20),
    2030: date(2030, 6, 21),
    2031: date(2031, 6, 21),
    2032: date(2032, 6, 20),
    2033: date(2033, 6, 20),
    2034: date(2034, 6, 21),
    2035: date(2035, 6, 21),
}

# Feriados adicionales de un año (elecciones, censos, feriados puntuales).
# Ejemplo: {2029: frozenset({date(2029, 11, 15)})}
FERIADOS_ESPECIALES: dict[int, frozenset[date]] = {}

# Traslados excepcionales: fecha original -> fecha oficial.
# Ejemplo: {date(2027, 10, 31): date(2027, 10, 30)}
FERIADOS_REEMPLAZADOS: dict[date, date] = {}


def _domingo_de_pascua(anio: int) -> date:
    """Domingo de Pascua (algoritmo gregoriano de Meeus/Jones/Butcher)."""
    a = anio % 19
    b = anio // 100
    c = anio % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return date(anio, mes, dia)


def _trasladar_al_lunes(fecha: date) -> date:
    """Aplica la Ley N° 19.668 a un feriado trasladable.

    Martes, miércoles o jueves -> lunes de esa misma semana.
    Viernes -> lunes de la semana siguiente.
    Sábado, domingo o lunes -> sin cambio.
    """
    if fecha.weekday() in (1, 2, 3):
        return fecha - timedelta(days=fecha.weekday())
    if fecha.weekday() == 4:
        return fecha + timedelta(days=3)
    return fecha


@lru_cache(maxsize=32)
def feriados_de(anio: int) -> frozenset[date]:
    """Feriados nacionales del año indicado."""
    feriados: set[date] = {
        date(anio, mes, dia) for mes, dia in _FERIADOS_FIJOS
    }

    pascua = _domingo_de_pascua(anio)
    feriados.add(pascua - timedelta(days=2))  # Viernes Santo
    feriados.add(pascua - timedelta(days=1))  # Sábado Santo

    for mes, dia in _FERIADOS_TRASLADABLES:
        feriados.add(_trasladar_al_lunes(date(anio, mes, dia)))

    pueblos_indigenas = _PUEBLOS_INDIGENAS.get(anio)
    if pueblos_indigenas is not None:
        feriados.add(pueblos_indigenas)

    feriados.update(FERIADOS_ESPECIALES.get(anio, frozenset()))

    for original, oficial in FERIADOS_REEMPLAZADOS.items():
        if original.year == anio:
            feriados.discard(original)
            feriados.add(oficial)

    return frozenset(feriados)


def es_feriado(fecha: date) -> bool:
    """Indica si la fecha es un feriado nacional."""
    return fecha in feriados_de(fecha.year)


def es_dia_habil(fecha: date) -> bool:
    """Día hábil: de lunes a viernes y que no sea feriado."""
    return fecha.weekday() < 5 and not es_feriado(fecha)


def sumar_dias_habiles(inicio: date, dias: int) -> date:
    """Suma días hábiles (lunes a viernes, excluyendo feriados)."""
    actual = inicio
    restantes = dias
    while restantes > 0:
        actual += timedelta(days=1)
        if es_dia_habil(actual):
            restantes -= 1
    return actual
