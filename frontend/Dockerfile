# Etapa 1: compilar el frontend con Node.
FROM node:22-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# El frontend usa /api/v1 por defecto. Nginx se encarga del proxy al backend.
ARG VITE_API_URL=/api/v1
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build

# Etapa 2: servir los archivos estáticos y hacer proxy de la API con Nginx.
FROM nginx:1.27-alpine AS runtime

# envsubst se usa para inyectar DOMAIN en las plantillas de Nginx.
RUN apk add --no-cache gettext

# Configuración común y plantillas HTTP/HTTPS. El entrypoint de la imagen
# elige una según TLS_ENABLED y la existencia del certificado de Let's Encrypt.
COPY nginx/00-csp-map.conf /etc/nginx/conf.d/00-csp-map.conf
COPY nginx/snippets/ /etc/nginx/snippets/
COPY nginx/templates/ /etc/nginx/custom-templates/
COPY nginx/entrypoint.sh /usr/local/bin/nginx-entrypoint.sh
RUN chmod 755 /usr/local/bin/nginx-entrypoint.sh \
    && rm -f /etc/nginx/conf.d/default.conf

COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80 443

ENTRYPOINT ["/usr/local/bin/nginx-entrypoint.sh"]
CMD ["nginx", "-g", "daemon off;"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -qO- http://127.0.0.1/healthz >/dev/null 2>&1 || exit 1
