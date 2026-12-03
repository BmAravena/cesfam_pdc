"""Pruebas unitarias de validación y normalización de RUT chileno."""

import pytest

from backend.core.rut import (
    RutInvalido,
    calcular_digito_verificador,
    limpiar_rut,
    validar_rut,
)


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("12345678-5", "12345678-5"),
        ("12.345.678-5", "12345678-5"),
        (" 12 345 678 5 ", "12345678-5"),
        ("1000005-k", "1000005-K"),
    ],
)
def test_validar_rut_normaliza_formatos(entrada: str, esperado: str) -> None:
    assert validar_rut(entrada) == esperado


@pytest.mark.parametrize(
    ("cuerpo", "digito"),
    [
        ("12345678", "5"),
        ("11111111", "1"),
        ("22222222", "2"),
        ("1000005", "K"),
    ],
)
def test_calcular_digito_verificador(cuerpo: str, digito: str) -> None:
    assert calcular_digito_verificador(cuerpo) == digito


def test_calcular_digito_verificador_retorna_k() -> None:
    assert calcular_digito_verificador("1000005") == "K"


@pytest.mark.parametrize(
    "entrada",
    [
        "",
        "   ",
        "abc",
        "12345678",
        "12345678-9",
        "0-0",
        "999999999-9",
    ],
)
def test_validar_rut_rechaza_valores_invalidos(entrada: str) -> None:
    with pytest.raises(RutInvalido):
        validar_rut(entrada)


def test_limpiar_rut_no_valida_solo_normaliza() -> None:
    assert limpiar_rut(" 12.345.678-k ") == "12345678K"
    assert limpiar_rut("sin-formato") == "SINFORMATO"
