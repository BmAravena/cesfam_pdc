"""Fixtures compartidas para las pruebas de integración de la API.

Las pruebas de integración necesitan un PostgreSQL real porque el esquema usa
tipos y consultas específicas de Postgres (JSONB, INET, jsonb_each_text).

Por defecto se conectan a la base local que levanta `tests/docker-compose.yml`:

    docker compose -f tests/docker-compose.yml up -d
    pytest tests/integracion

También se puede apuntar a otra base dedicada con `TEST_DATABASE_URL`. La URL
debe incluir la palabra "test" en el nombre de la base y no puede ser la misma
que `DATABASE_URL_POSTGRES` (la base real).
"""

import os
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from pathlib import Path

import pytest
import pytest_asyncio

# Valores mínimos para poder importar la app en entornos sin .env (CI).
# Si existe un .env, se respeta su configuración para detectar correctamente
# cuál es la base real y no confundirla con la de pruebas.
_RAIZ = Path(__file__).resolve().parents[2]
_USANDO_URL_FALLBACK = False
if not _RAIZ.joinpath(".env").exists():
    if not os.getenv("DATABASE_URL_POSTGRES"):
        _USANDO_URL_FALLBACK = True
    os.environ.setdefault(
        "DATABASE_URL_POSTGRES",
        "postgresql+asyncpg://postgres:postgres@127.0.0.1:55432/cesfam_test",
    )
os.environ.setdefault("SECRET_KEY", "clave-solo-para-pruebas")
# Las pruebas de documentación necesitan Swagger/OpenAPI habilitados.
os.environ.setdefault("DOCS_ENABLED", "true")

from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlalchemy.engine import URL, make_url  # noqa: E402
from sqlalchemy.ext.asyncio import (  # noqa: E402
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from backend.core.config import settings  # noqa: E402
from backend.core.security import hash_password  # noqa: E402
from backend.db import models  # noqa: E402,F401  (registra las tablas)
from backend.db.models.establecimiento import Establecimiento  # noqa: E402
from backend.db.models.rol import Rol  # noqa: E402
from backend.db.models.usuario import Usuario  # noqa: E402
from backend.db.session import Base, get_db  # noqa: E402
from backend.main import app  # noqa: E402
from backend.services.authz import ROL_ADMIN, ROL_COMUNAL, ROL_LOCAL  # noqa: E402

URL_POR_DEFECTO = (
    "postgresql+asyncpg://postgres:postgres@127.0.0.1:55432/cesfam_test"
)
PASSWORD_PRUEBA = "ClaveSegura1!"


def _url_de_pruebas() -> URL:
    raw = os.getenv("TEST_DATABASE_URL", URL_POR_DEFECTO)
    url = make_url(raw)

    if url.get_backend_name() == "postgresql" and not url.drivername.endswith(
        "+asyncpg"
    ):
        url = url.set(drivername="postgresql+asyncpg")

    produccion = make_url(settings.DATABASE_URL_POSTGRES)
    misma_base = (
        url.host,
        url.port,
        url.database,
    ) == (
        produccion.host,
        produccion.port,
        produccion.database,
    )
    if misma_base and not _USANDO_URL_FALLBACK:
        raise pytest.UsageError(
            "TEST_DATABASE_URL apunta a la base real. Usa una base de pruebas."
        )
    if "test" not in (url.database or "").lower():
        raise pytest.UsageError(
            "El nombre de TEST_DATABASE_URL debe contener 'test'."
        )

    return url


@pytest_asyncio.fixture(scope="session")
async def db_engine() -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(_url_de_pruebas(), pool_pre_ping=True)

    try:
        async with engine.connect() as conexion:
            await conexion.execute(text("SELECT 1"))
    except Exception as exc:  # pragma: no cover - depende del entorno
        await engine.dispose()
        pytest.skip(
            "No se pudo conectar a la base de pruebas "
            f"({type(exc).__name__}: {exc}). "
            "Levanta PostgreSQL con: "
            "docker compose -f tests/docker-compose.yml up -d"
        )

    async with engine.begin() as conexion:
        await conexion.run_sync(Base.metadata.drop_all)
        await conexion.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conexion:
        await conexion.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(
        db_engine,
        expire_on_commit=False,
        autoflush=False,
    )
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture(autouse=True)
async def _limpiar_tablas(
    db_engine: AsyncEngine,
) -> AsyncGenerator[None, None]:
    yield
    tablas = ", ".join(f'"{tabla.name}"' for tabla in Base.metadata.sorted_tables)
    async with db_engine.begin() as conexion:
        await conexion.execute(
            text(f"TRUNCATE {tablas} RESTART IDENTITY CASCADE")
        )


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as cliente:
        yield cliente
    app.dependency_overrides.clear()


@dataclass(frozen=True)
class DatosBase:
    id_rol_admin: int
    id_rol_comunal: int
    id_rol_local: int
    id_establecimiento_uno: int
    id_establecimiento_dos: int
    email_admin: str
    email_comunal: str
    email_local: str


@pytest_asyncio.fixture
async def datos_base(db_session: AsyncSession) -> DatosBase:
    rol_admin = Rol(
        nombre_rol=ROL_ADMIN,
        descripcion="Administrador del Sistema",
    )
    rol_comunal = Rol(
        nombre_rol=ROL_COMUNAL,
        descripcion="Encargado OIRS Comunal",
    )
    rol_local = Rol(
        nombre_rol=ROL_LOCAL,
        descripcion="Funcionario Local",
    )
    establecimiento_uno = Establecimiento(
        nombre_centro="CESFAM Padre Las Casas",
        tipo_centro="CESFAM",
        direccion="Av. Principal 100",
    )
    establecimiento_dos = Establecimiento(
        nombre_centro="CECOSF San Antonio",
        tipo_centro="CECOSF",
        direccion="Calle Secundaria 200",
    )
    db_session.add_all(
        [
            rol_admin,
            rol_comunal,
            rol_local,
            establecimiento_uno,
            establecimiento_dos,
        ]
    )
    await db_session.flush()

    email_admin = "admin@cesfam.cl"
    email_comunal = "comunal@cesfam.cl"
    email_local = "local@cesfam.cl"
    db_session.add_all(
        [
            Usuario(
                rut="11111111-1",
                nombre="Administrador de Prueba",
                email=email_admin,
                password_hash=hash_password(PASSWORD_PRUEBA),
                id_rol=rol_admin.id_rol,
                id_establecimiento=None,
            ),
            Usuario(
                rut="22222222-2",
                nombre="Encargada Comunal",
                email=email_comunal,
                password_hash=hash_password(PASSWORD_PRUEBA),
                id_rol=rol_comunal.id_rol,
                id_establecimiento=None,
            ),
            Usuario(
                rut="12345678-5",
                nombre="Funcionario Local",
                email=email_local,
                password_hash=hash_password(PASSWORD_PRUEBA),
                id_rol=rol_local.id_rol,
                id_establecimiento=establecimiento_uno.id_establecimiento,
            ),
        ]
    )
    await db_session.commit()

    return DatosBase(
        id_rol_admin=rol_admin.id_rol,
        id_rol_comunal=rol_comunal.id_rol,
        id_rol_local=rol_local.id_rol,
        id_establecimiento_uno=establecimiento_uno.id_establecimiento,
        id_establecimiento_dos=establecimiento_dos.id_establecimiento,
        email_admin=email_admin,
        email_comunal=email_comunal,
        email_local=email_local,
    )


async def _iniciar_sesion(client: AsyncClient, email: str) -> str:
    respuesta = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": PASSWORD_PRUEBA},
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["access_token"]


@pytest_asyncio.fixture
async def headers_admin(
    client: AsyncClient,
    datos_base: DatosBase,
) -> dict[str, str]:
    token = await _iniciar_sesion(client, datos_base.email_admin)
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def headers_comunal(
    client: AsyncClient,
    datos_base: DatosBase,
) -> dict[str, str]:
    token = await _iniciar_sesion(client, datos_base.email_comunal)
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def headers_local(
    client: AsyncClient,
    datos_base: DatosBase,
) -> dict[str, str]:
    token = await _iniciar_sesion(client, datos_base.email_local)
    return {"Authorization": f"Bearer {token}"}
