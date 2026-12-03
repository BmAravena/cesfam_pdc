"""Pruebas unitarias de lógica de servicios sin base de datos."""

from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from backend.services.encuesta_satisfaccion_service import (
    EncuestaSatisfaccionService,
    _celda_segura,
    _valor_dimension,
)
from backend.services.exceptions import PermissionDenied
from backend.services.requerimiento_oirs_service import (
    DIAS_HABILES_PLAZO,
    RequerimientoOirsService,
    sumar_dias_habiles,
)


@pytest.mark.parametrize(
    ("inicio", "dias", "esperado"),
    [
        (date(2026, 1, 2), 1, date(2026, 1, 5)),  # viernes -> lunes
        (date(2026, 1, 3), 1, date(2026, 1, 5)),  # sábado -> lunes
        (date(2026, 1, 5), 5, date(2026, 1, 12)),  # semana completa
        (date(2026, 1, 5), 0, date(2026, 1, 5)),
    ],
)
def test_sumar_dias_habiles(inicio: date, dias: int, esperado: date) -> None:
    assert sumar_dias_habiles(inicio, dias) == esperado


def test_plazo_legal_es_de_quince_dias_habiles() -> None:
    inicio = date(2026, 1, 5)  # lunes
    assert DIAS_HABILES_PLAZO == 15
    assert sumar_dias_habiles(inicio, DIAS_HABILES_PLAZO) == inicio + timedelta(
        days=21
    )


def _usuario(rol: str, id_establecimiento: int | None) -> SimpleNamespace:
    return SimpleNamespace(
        id_usuario=1,
        id_establecimiento=id_establecimiento,
        rol=SimpleNamespace(nombre_rol=rol),
    )


async def test_resumen_calcula_tasa_cumplimiento() -> None:
    service = RequerimientoOirsService(db=None)  # type: ignore[arg-type]
    service.repo = SimpleNamespace(
        resumen=AsyncMock(
            return_value={
                "total": 10,
                "abiertos": 4,
                "respondidos": 6,
                "vencidos": 2,
            }
        )
    )

    resultado = await service.resumen(_usuario("Administrador del Sistema", None))

    assert resultado["tasa_cumplimiento"] == 80.0


async def test_resumen_sin_casos_reporta_cien_por_ciento() -> None:
    service = RequerimientoOirsService(db=None)  # type: ignore[arg-type]
    service.repo = SimpleNamespace(
        resumen=AsyncMock(
            return_value={
                "total": 0,
                "abiertos": 0,
                "respondidos": 0,
                "vencidos": 0,
            }
        )
    )

    resultado = await service.resumen(_usuario("Administrador del Sistema", None))

    assert resultado["tasa_cumplimiento"] == 100.0


async def test_funcionario_local_sin_sede_no_puede_ver_reclamos() -> None:
    service = RequerimientoOirsService(db=None)  # type: ignore[arg-type]

    resultado = await service.resumen_reclamos(_usuario("Funcionario Local", None))

    assert resultado == {"total_reclamos": 0, "por_establecimiento": []}


def test_establecimiento_efectivo_para_rol_global() -> None:
    service = EncuestaSatisfaccionService(db=None)  # type: ignore[arg-type]
    usuario = _usuario("Encargado OIRS Comunal", None)

    assert service.establecimiento_efectivo(usuario, 7) == 7
    assert service.establecimiento_efectivo(usuario, None) is None


def test_establecimiento_efectivo_para_funcionario_local() -> None:
    service = EncuestaSatisfaccionService(db=None)  # type: ignore[arg-type]
    usuario = _usuario("Funcionario Local", 3)

    assert service.establecimiento_efectivo(usuario, None) == 3
    assert service.establecimiento_efectivo(usuario, 3) == 3

    with pytest.raises(PermissionDenied):
        service.establecimiento_efectivo(usuario, 4)


def test_establecimiento_efectivo_local_sin_sede_falla() -> None:
    service = EncuestaSatisfaccionService(db=None)  # type: ignore[arg-type]

    with pytest.raises(PermissionDenied):
        service.establecimiento_efectivo(_usuario("Funcionario Local", None), None)


def test_valor_dimension_usa_claves_legacy() -> None:
    assert _valor_dimension({"calidad": 4}, "calidad_atencion") == 4
    assert _valor_dimension({"trato": 2}, "trato_personal") == 2
    assert _valor_dimension({"calidad_atencion": 5, "calidad": 1}, "calidad_atencion") == 5
    assert _valor_dimension({}, "tiempo_espera") is None


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        ("texto normal", "texto normal"),
        ("=SUMA(A1:A2)", "'=SUMA(A1:A2)"),
        ("+56 9 1234 5678", "'+56 9 1234 5678"),
        ("-5", "'-5"),
        ("@usuario", "'@usuario"),
        (None, ""),
    ],
)
def test_celda_segura_evita_formulas_en_csv(valor: object, esperado: str) -> None:
    assert _celda_segura(valor) == esperado
