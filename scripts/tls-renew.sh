#!/bin/sh
# Renueva los certificados (solo actúa cuando corresponde) y recarga Nginx.
# Pensado para cron en EC2:
#   0 3 * * * cd /ruta/al/proyecto && ./scripts/tls-renew.sh >> /var/log/cesfam-tls.log 2>&1
set -eu

# Evita que Git Bash en Windows convierta rutas internas como /var/www/certbot.
export MSYS_NO_PATHCONV=1

RAIZ="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$RAIZ"

docker compose run --rm certbot renew \
    --webroot -w /var/www/certbot \
    --quiet

docker compose exec -T web nginx -s reload
echo "[$(date -Iseconds)] renovación verificada y Nginx recargado"
