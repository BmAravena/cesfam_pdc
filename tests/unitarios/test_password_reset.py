"""Pruebas unitarias de generación y hashing de tokens de recuperación."""

import re

from backend.core.password_reset import generar_token_reset, hash_token_reset


def test_token_reset_es_aleatorio_y_apto_para_url() -> None:
    token = generar_token_reset()

    assert len(token) >= 40
    assert re.fullmatch(r"[A-Za-z0-9_\-]+", token)


def test_tokens_distintos_no_colisionan() -> None:
    assert generar_token_reset() != generar_token_reset()


def test_hash_es_sha256_determinista_y_no_expone_el_token() -> None:
    token = "token-de-prueba"
    hashed = hash_token_reset(token)

    assert hashed == hash_token_reset(token)
    assert hashed != token
    assert re.fullmatch(r"[0-9a-f]{64}", hashed)
