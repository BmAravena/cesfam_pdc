#!/bin/sh
set -eu

# En un despliegue de una sola instancia, aplicar las migraciones al arrancar
# simplifica el primer despliegue. Para escalar el backend, usar
# RUN_MIGRATIONS=false y ejecutar `alembic upgrade head` una sola vez.
#
# Si la base no está disponible al arrancar, se reintenta con espera en vez de
# salir al primer fallo. Así un corte temporal de Supabase no deja el backend
# en un ciclo de reinicios inmediatos.
if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
    MAX_INTENTOS="${MIGRATION_MAX_INTENTOS:-10}"
    ESPERA="${MIGRATION_RETRY_SEGUNDOS:-5}"
    intento=1

    echo "[entrypoint] Aplicando migraciones de Alembic..."
    until python -m alembic upgrade head; do
        if [ "$intento" -ge "$MAX_INTENTOS" ]; then
            echo "[entrypoint] No se pudieron aplicar las migraciones tras $MAX_INTENTOS intentos."
            exit 1
        fi
        echo "[entrypoint] Base no disponible. Reintentando en ${ESPERA}s (intento ${intento}/${MAX_INTENTOS})..."
        sleep "$ESPERA"
        intento=$((intento + 1))
    done
fi

# Permite ejecutar comandos puntuales:
# docker compose run --rm backend python -m backend.db.scripts.seed_admin ...
if [ "$#" -gt 0 ]; then
    exec "$@"
fi

WORKERS="${WEB_CONCURRENCY:-1}"
FORWARDED_ALLOW_IPS="${FORWARDED_ALLOW_IPS:-*}"

exec uvicorn backend.main:app \
    --host 0.0.0.0 \
    --port "${PORT:-8000}" \
    --workers "$WORKERS" \
    --proxy-headers \
    --forwarded-allow-ips "$FORWARDED_ALLOW_IPS"
