#!/bin/sh
# Emite el primer certificado de Let's Encrypt y recarga Nginx en modo HTTPS.
# Uso: ./scripts/tls-init.sh [--staging]
set -eu

# Evita que Git Bash en Windows convierta rutas internas como /var/www/certbot.
export MSYS_NO_PATHCONV=1

RAIZ="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$RAIZ"

leer_env() {
    clave="$1"
    valor="$(grep -E "^${clave}=" .env | tail -n 1 | cut -d= -f2-)"
    printf '%s' "$valor" | sed -e 's/^"//' -e 's/"$//'
}

DOMAIN="${DOMAIN:-$(leer_env DOMAIN)}"
EMAIL="${CERTBOT_EMAIL:-$(leer_env CERTBOT_EMAIL)}"
TLS="${TLS_ENABLED:-$(leer_env TLS_ENABLED)}"
STAGING="${1:-}"

if [ "$TLS" != "true" ]; then
    echo "ERROR: define TLS_ENABLED=true en .env antes de emitir el certificado" >&2
    exit 1
fi
if [ -z "$DOMAIN" ]; then
    echo "ERROR: define DOMAIN en .env" >&2
    exit 1
fi
if [ -z "$EMAIL" ]; then
    echo "ERROR: define CERTBOT_EMAIL en .env" >&2
    exit 1
fi

echo "Emitiendo certificado para ${DOMAIN}..."
docker compose run --rm certbot certonly \
    --webroot -w /var/www/certbot \
    -d "$DOMAIN" \
    --email "$EMAIL" \
    --agree-tos \
    --non-interactive \
    $STAGING

echo "Reiniciando Nginx para activar HTTPS..."
docker compose restart web

echo "Listo. Verifica: https://${DOMAIN}/health"
