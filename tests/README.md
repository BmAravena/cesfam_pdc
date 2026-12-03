# Pruebas

Este directorio contiene las pruebas del backend con **pytest**.

```text
tests/
├── unitarios/     # Lógica pura: RUT, contacto, schemas, JWT, RBAC, fechas
└── integracion/   # API FastAPI contra un PostgreSQL real
```

## Instalación

Desde la raíz del proyecto, con el entorno virtual activo:

```bash
pip install -r requirements-dev.txt
```

## Pruebas unitarias

No necesitan base de datos ni red:

```bash
pytest tests/unitarios
```

## Pruebas de integración

Usan PostgreSQL porque el esquema emplea `JSONB`, `INET` y funciones SQL
propias de Postgres. Se levanta una base desechable con Docker:

```bash
docker compose -f tests/docker-compose.yml up -d
pytest tests/integracion
```

La base queda en `127.0.0.1:55432`, con nombre `cesfam_test`. Para detenerla:

```bash
docker compose -f tests/docker-compose.yml down
```

También se puede usar otra base dedicada mediante `TEST_DATABASE_URL`:

```bash
TEST_DATABASE_URL="postgresql+asyncpg://usuario:clave@host:5432/mi_base_test" \
  pytest tests/integracion
```

### Protecciones

`tests/integracion/conftest.py` se niega a ejecutar si:

- la URL de pruebas es la misma que `DATABASE_URL_POSTGRES` (base real), o
- el nombre de la base no contiene la palabra `test`.

Si no hay conexión disponible, las pruebas de integración se **omiten** con un
mensaje que indica cómo levantar la base; las unitarias siguen ejecutándose.

Cada prueba crea un esquema limpio al inicio de la sesión y vacía las tablas
entre casos con `TRUNCATE ... RESTART IDENTITY CASCADE`. Nunca se toca la base
de producción.

## Todas las pruebas

```bash
pytest
```

## Cobertura actual

- **Unitarias:** validación de RUT, contacto, encuestas y requerimientos;
  hashing de contraseñas y JWT; roles RBAC; zonas horarias; generación de
  tokens de recuperación; reglas de servicios (plazos hábiles, tasas de
  cumplimiento, alcance por rol y escape de fórmulas en CSV).
- **Integración:** salud y OpenAPI; autenticación, perfil y reset de
  contraseña; CRUD de establecimientos con permisos; ingreso y seguimiento
  público de requerimientos; ingreso de encuestas anónimas; bandeja, detalle,
  resumen, cambio de estado y respuesta de requerimientos con alcance por rol.
