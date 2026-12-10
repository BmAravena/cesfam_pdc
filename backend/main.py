"""Punto de entrada de la API OIRS de CESFAM Padre Las Casas."""

import logging
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.v1.router import api_router
from backend.core.config import settings
from backend.db.session import close_db, get_db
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
    yield
    await close_db()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    # Documentación técnica bajo el prefijo de la API. Nginx solo reenvía
    # /api/ al backend, así que estas rutas funcionan a través del proxy.
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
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
