#!/bin/sh
set -eu

DOMAIN="${DOMAIN:-}"
TLS_ENABLED="${TLS_ENABLED:-false}"
TEMPLATES="/etc/nginx/custom-templates"
OUTPUT="/etc/nginx/conf.d/default.conf"

if [ "$TLS_ENABLED" != "true" ]; then
    echo "[nginx] TLS_ENABLED=false: sirviendo HTTP sin TLS"
    envsubst '${DOMAIN}' < "$TEMPLATES/http-only.conf.template" > "$OUTPUT"
else
    if [ -z "$DOMAIN" ]; then
        echo "[nginx] ERROR: TLS_ENABLED=true requiere definir DOMAIN en .env" >&2
        exit 1
    fi

    CERT="/etc/letsencrypt/live/${DOMAIN}/fullchain.pem"
    KEY="/etc/letsencrypt/live/${DOMAIN}/privkey.pem"

    if [ -f "$CERT" ] && [ -f "$KEY" ]; then
        echo "[nginx] Certificado encontrado para ${DOMAIN}: HTTPS activo"
        envsubst '${DOMAIN}' < "$TEMPLATES/https.conf.template" > "$OUTPUT"
    else
        echo "[nginx] Certificado no encontrado para ${DOMAIN}: modo bootstrap HTTP + ACME"
        envsubst '${DOMAIN}' < "$TEMPLATES/http-bootstrap.conf.template" > "$OUTPUT"
    fi
fi

exec "$@"
