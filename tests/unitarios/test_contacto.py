"""Pruebas unitarias de validación del dato de contacto ciudadano."""

import pytest

from backend.core.contacto import es_contacto_valido


@pytest.mark.parametrize(
    "contacto",
    [
        "persona@correo.cl",
        "nombre.apellido+etiqueta@sub.dominio.cl",
        "+56 9 1234 5678",
        "9 1234 5678",
        "+56 (9) 1234-5678",
        "56912345678",
    ],
)
def test_acepta_correos_y_telefonos_validos(contacto: str) -> None:
    assert es_contacto_valido(contacto) is True


@pytest.mark.parametrize(
    "contacto",
    [
        "",
        "   ",
        "hola",
        "correo@",
        "@correo.cl",
        "correo@dominio",
        "1234",
        "1234567",
        "+56 abc def ghi",
        "9 123 456",  # solo 7 dígitos
    ],
)
def test_rechaza_contactos_invalidos(contacto: str) -> None:
    assert es_contacto_valido(contacto) is False


def test_ignora_espacios_alrededor() -> None:
    assert es_contacto_valido("  persona@correo.cl  ") is True
