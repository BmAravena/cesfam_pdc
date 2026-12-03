"""Pruebas unitarias de las reglas RBAC multi-sede."""

import pytest

from backend.services.authz import (
    ROL_ADMIN,
    ROL_COMUNAL,
    ROL_LOCAL,
    puede_acceder_establecimiento,
    tiene_alcance_global,
)


@pytest.mark.parametrize("rol", [ROL_ADMIN, ROL_COMUNAL])
def test_roles_globales_acceden_a_cualquier_sede(rol: str) -> None:
    assert tiene_alcance_global(rol) is True
    assert puede_acceder_establecimiento(rol, 1, 99) is True


def test_funcionario_local_solo_accede_a_su_sede() -> None:
    assert tiene_alcance_global(ROL_LOCAL) is False
    assert puede_acceder_establecimiento(ROL_LOCAL, 5, 5) is True
    assert puede_acceder_establecimiento(ROL_LOCAL, 5, 6) is False


def test_rol_desconocido_no_tiene_alcance_global() -> None:
    assert tiene_alcance_global("Rol Inventado") is False
    assert puede_acceder_establecimiento("Rol Inventado", 1, 2) is False
