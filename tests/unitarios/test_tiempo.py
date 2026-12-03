"""Pruebas unitarias de conversión de fechas a la zona horaria de Chile."""

from datetime import date, datetime, timezone

from backend.core.tiempo import a_hora_chile, ahora_chile, hoy_chile


def test_convierte_utc_a_horario_de_verano_chileno() -> None:
    # Enero: UTC-3 en America/Santiago.
    fecha = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)

    local = a_hora_chile(fecha)

    assert (local.hour, local.minute) == (9, 0)
    assert local.utcoffset().total_seconds() == -3 * 3600


def test_convierte_utc_a_horario_de_invierno_chileno() -> None:
    # Julio: UTC-4 en America/Santiago.
    fecha = datetime(2026, 7, 15, 12, 0, tzinfo=timezone.utc)

    local = a_hora_chile(fecha)

    assert (local.hour, local.minute) == (8, 0)
    assert local.utcoffset().total_seconds() == -4 * 3600


def test_fecha_naive_se_interpreta_como_utc() -> None:
    local = a_hora_chile(datetime(2026, 1, 15, 12, 0))

    assert local.hour == 9


def test_ahora_chile_y_hoy_chile_tienen_zona_local() -> None:
    ahora = ahora_chile()

    assert ahora.tzinfo is not None
    assert ahora.utcoffset().total_seconds() in (-3 * 3600, -4 * 3600)
    assert isinstance(hoy_chile(), date)
