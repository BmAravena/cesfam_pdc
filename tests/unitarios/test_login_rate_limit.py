"""Pruebas unitarias del hashing usado por el control de intentos de login."""

from backend.services.login_rate_limit import hash_email


def test_hash_email_normaliza_mayusculas_y_espacios() -> None:
    assert hash_email("  Admin@Cesfam.CL ") == hash_email("admin@cesfam.cl")


def test_hash_email_no_expone_el_correo() -> None:
    correo = "persona@cesfam.cl"
    resultado = hash_email(correo)

    assert len(resultado) == 64
    assert correo not in resultado


def test_hash_email_es_determinista() -> None:
    assert hash_email("local@cesfam.cl") == hash_email("local@cesfam.cl")
