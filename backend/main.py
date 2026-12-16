"""Punto de entrada de la API OIRS de CESFAM Padre Las Casas."""

import logging
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import (
    InterfaceError,
    InternalError,
    OperationalError,
    SQLAlchemyError,
)
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.v1.router import api_router
from backend.core.config import settings
from backend.db.session import close_db, engine, get_db
from backend.services.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    PermissionDenied,
    ServiceError,
)

# Logging básico y uniforme. Uvicorn configura sus propios loggers; esto
# asegura que los mensajes de la aplicación (incluidos los errores no
# controlados) tengan formato y nivel consistentes.
logging.basicConfig(
    level=settings.LOG_LEVEL.upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("cesfam.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Calienta una conexión al arrancar para que el primer login/request no
    # pague el handshake inicial con el pooler. Si la base no está disponible,
    # la aplicación igual inicia y /health lo reporta como 503.
    try:
        async with engine.connect() as conexion:
            await conexion.execute(text("SELECT 1"))
        logger.info("startup_db_warmup=ok")
    except (SQLAlchemyError, OSError):
        logger.warning("startup_db_warmup=failed")

    yield
    await close_db()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    # Documentación técnica bajo el prefijo de la API. Nginx solo reenvía
    # /api/ al backend, así que estas rutas funcionan a través del proxy.
    # DOCS_ENABLED=false deshabilita Swagger, ReDoc y el esquema OpenAPI.
    docs_url=f"{settings.API_V1_STR}/docs" if settings.DOCS_ENABLED else None,
    redoc_url=f"{settings.API_V1_STR}/redoc" if settings.DOCS_ENABLED else None,
    openapi_url=(
        f"{settings.API_V1_STR}/openapi.json"
        if settings.DOCS_ENABLED
        else None
    ),
)

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["raíz"], summary="Información de la API")
async def raiz() -> dict[str, str]:
    return {"nombre": settings.PROJECT_NAME, "version": settings.VERSION}


@app.get(
    "/health",
    tags=["raíz"],
    summary="Estado del servicio",
    response_model=None,
)
async def health(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> JSONResponse:
    """Verifica que la API y la base de datos respondan.

    Devuelve 503 si la base no está disponible para que Docker (o el
    balanceador) pueda marcar el servicio como no saludable.
    """
    try:
        await db.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError):
        logger.warning("health_check_failed database=unavailable")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "error", "database": "unavailable"},
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"status": "ok", "database": "ok"},
    )


# --- Traducción de excepciones de negocio a respuestas HTTP ---


def _error_response(exc: ServiceError, status_code: int) -> JSONResponse:
    content: dict[str, str] = {"detail": str(exc)}
    if exc.campo:
        content["campo"] = exc.campo
    return JSONResponse(status_code=status_code, content=content)


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    return _error_response(exc, status.HTTP_404_NOT_FOUND)


@app.exception_handler(ConflictError)
async def conflict_handler(request: Request, exc: ConflictError):
    return _error_response(exc, status.HTTP_400_BAD_REQUEST)


@app.exception_handler(BusinessRuleError)
async def business_rule_handler(request: Request, exc: BusinessRuleError):
    return _error_response(exc, status.HTTP_400_BAD_REQUEST)


@app.exception_handler(PermissionDenied)
async def permission_denied_handler(request: Request, exc: PermissionDenied):
    return _error_response(exc, status.HTTP_403_FORBIDDEN)


# Errores de asyncpg que indican que el servidor no está disponible. Incluye
# el caso de Supabase pausado, que responde con InternalServerError
# "(ENOTFOUND) tenant/user ... not found" en vez de un error de conexión.
_ERRORES_ASYNCPG_NO_DISPONIBLE = frozenset(
    {
        "CannotConnectNowError",
        "ConnectionDoesNotExistError",
        "ConnectionFailureError",
        "ConnectionRejectionError",
        "InternalServerError",
        "InvalidAuthorizationSpecificationError",
        "InvalidPasswordError",
        "TooManyConnectionsError",
    }
)


def _es_error_de_conexion(exc: SQLAlchemyError) -> bool:
    """Distingue una caída de la base de un error de datos o de código."""
    if isinstance(exc, (OperationalError, InterfaceError, InternalError)):
        return True
    if getattr(exc, "connection_invalidated", False):
        return True

    original = getattr(exc, "orig", None)
    if original is None:
        return False
    if isinstance(original, (ConnectionError, TimeoutError, OSError)):
        return True

    nombres = {tipo.__name__ for tipo in type(original).__mro__}
    if nombres & _ERRORES_ASYNCPG_NO_DISPONIBLE:
        return True

    mensaje = str(original).lower()
    return any(
        marca in mensaje
        for marca in ("tenant/user", "enotfound", "connection refused")
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(
    request: Request,
    exc: SQLAlchemyError,
) -> JSONResponse:
    """Traduce una caída de la base a 503 y no a un 500 genérico."""
    if _es_error_de_conexion(exc):
        logger.warning(
            "database_unavailable method=%s path=%s",
            request.method,
            request.url.path,
            exc_info=exc,
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "detail": (
                    "El servicio no está disponible temporalmente. "
                    "Intente nuevamente en unos minutos."
                )
            },
            headers={
                "Retry-After": str(settings.DB_UNAVAILABLE_RETRY_AFTER)
            },
        )

    logger.error(
        "database_error method=%s path=%s",
        request.method,
        request.url.path,
        exc_info=exc,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Error interno del servidor"},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Captura errores no controlados sin exponer detalles al cliente.

    El stack trace queda en el log del servidor (con método y ruta); la
    respuesta solo devuelve un mensaje genérico.
    """
    logger.exception(
        "unhandled_error method=%s path=%s",
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Error interno del servidor"},
    )
