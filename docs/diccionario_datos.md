# Diccionario de datos — Sistema OIRS

**Departamento de Salud Municipal de Padre Las Casas**
Modelo relacional (ACID/RBAC) + documental (JSONB).

Arquitectura **multi-sede**: una sola base de datos y un solo esquema; los
centros se discriminan con `id_establecimiento`. No es multi-tenancy por
esquema ni por base.

> `fecha_limite` se calcula en la capa de servicio (15 días hábiles,
> Ley N° 20.584), no mediante trigger, para mantener la lógica de feriados
> fuera de la base de datos.

---

## 1. `rol`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_rol` | `SERIAL` | PK | Identificador del rol |
| `nombre_rol` | `VARCHAR(50)` | UNIQUE, NOT NULL | Nombre del rol |
| `descripcion` | `VARCHAR(255)` | — | Descripción del perfil |

**Propósito:** define los perfiles de acceso de los funcionarios en el modelo
de seguridad RBAC.

Roles base: *Administrador del Sistema*, *Encargado OIRS Comunal*,
*Funcionario Local*.

---

## 2. `establecimiento`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_establecimiento` | `SERIAL` | PK | Identificador del centro |
| `nombre_centro` | `VARCHAR(120)` | NOT NULL | Nombre del centro |
| `tipo_centro` | `VARCHAR(60)` | NOT NULL | Tipo (CESFAM, CECOSF, etc.) |
| `direccion` | `VARCHAR(200)` | — | Dirección física del centro |

**Propósito:** almacena los centros de salud de la red municipal. Es la
dimensión que discrimina los datos entre sedes.

---

## 3. `usuario`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_usuario` | `SERIAL` | PK | Identificador del usuario |
| `rut` | `VARCHAR(12)` | UNIQUE, NOT NULL | RUT del funcionario |
| `nombre` | `VARCHAR(120)` | NOT NULL | Nombre completo |
| `email` | `VARCHAR(120)` | UNIQUE, NOT NULL | Correo institucional |
| `password_hash` | `VARCHAR(255)` | NOT NULL | Hash argon2 de la contraseña |
| `id_rol` | `INT` | FK → `rol`, NOT NULL | Rol asignado |
| `id_establecimiento` | `INT` | FK → `establecimiento`, NOT NULL | Centro base del usuario |
| `activo` | `BOOLEAN` | NOT NULL, DEFAULT `TRUE` | Borrado lógico: `FALSE` impide autenticarse |
| `fecha_baja` | `TIMESTAMPTZ` | — | Fecha en que se dio de baja al usuario |
| `token_version` | `INT` | NOT NULL, DEFAULT `0` | Se incrementa al cambiar la contraseña; invalida JWT anteriores |

**Propósito:** registra el personal administrativo y de salud autenticado, con
su rol y centro base.

**Borrado lógico:** `DELETE /api/v1/usuarios/{id}` no elimina la fila: marca
`activo = FALSE` y registra `fecha_baja`. El usuario conserva su historial en
`auditoria_log` y no puede autenticarse mientras esté inactivo. Se reactiva con
`PATCH /api/v1/usuarios/{id}` enviando `{"activo": true}`.

**RBAC multi-sede:** el centro es el *centro base*. Los roles con alcance
global (`Administrador del Sistema`, `Encargado OIRS Comunal`) pueden operar
sobre cualquier establecimiento; `Funcionario Local` solo sobre el suyo.
La consulta de `auditoria_log` es exclusiva del `Administrador del Sistema`.

---

## 4. `requerimiento_oirs`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_requerimiento` | `SERIAL` | PK | Identificador interno |
| `codigo_seguimiento` | `VARCHAR(20)` | UNIQUE, NOT NULL | Código para consulta pública |
| `tipo_solicitud` | `VARCHAR(30)` | NOT NULL | Tipo de solicitud |
| `detalle_solicitud` | `TEXT` | NOT NULL | Detalle; puede incluir datos de contacto voluntarios |
| `estado` | `VARCHAR(30)` | NOT NULL, DEFAULT `'Ingresado'`, CHECK | Estado del caso |
| `fecha_ingreso` | `DATE` | NOT NULL, DEFAULT `CURRENT_DATE` | Fecha de ingreso |
| `fecha_limite` | `DATE` | NOT NULL | Calculada: ingreso + 15 días hábiles |
| `es_anonimo` | `BOOLEAN` | NOT NULL, DEFAULT `FALSE` | Indica si no se dejaron datos de contacto |
| `id_establecimiento` | `INT` | FK → `establecimiento`, NOT NULL | Centro que recibe el caso |
| `respuesta` | `TEXT` | — | Respuesta de OIRS al ciudadano |
| `fecha_respuesta` | `TIMESTAMPTZ` | — | Momento en que se registró la respuesta (UTC) |

**Estados válidos:** `Ingresado`, `En Proceso`, `Respondido`, `Cerrado`,
`Rechazado`.

**Privacidad:** el ciudadano puede incluir voluntariamente nombre, RUT o email
en `detalle_solicitud`. Por eso la **consulta pública por código nunca expone
`detalle_solicitud`**.

---

## 5. `auditoria_log`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_log` | `BIGSERIAL` | PK | Identificador del evento |
| `id_usuario` | `INT` | FK → `usuario`, `ON DELETE SET NULL` | Usuario que ejecutó la acción |
| `id_establecimiento` | `INT` | FK → `establecimiento`, `ON DELETE SET NULL` | Centro donde ocurrió la acción |
| `accion` | `VARCHAR(150)` | NOT NULL | Acción registrada |
| `timestamp` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `CURRENT_TIMESTAMP` | Fecha y hora del evento |
| `ip_origen` | `INET` | — | IP de origen |

**Propósito:** registro inalterable de las transacciones de los usuarios.

**Reglas de integridad:**

- **Append-only:** el trigger `trg_auditoria_append_only` bloquea `UPDATE` y
  `DELETE`, incluso por SQL directo. La única excepción es la nulificación de
  `id_usuario` / `id_establecimiento` producida por `ON DELETE SET NULL`.
- `ON DELETE SET NULL` en las FK: el historial sobrevive a la baja de un
  usuario o establecimiento.
- El cambio de estado de un requerimiento y su log se escriben en la **misma
  transacción**.
- Convención de `accion`: `CAMBIO_ESTADO req=<id> <anterior>-><nuevo>`.

---

## 6. `encuesta_satisfaccion`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_encuesta` | `SERIAL` | PK | Identificador de la encuesta |
| `id_establecimiento` | `INT` | FK → `establecimiento`, NOT NULL | Centro evaluado |
| `fecha_respuesta` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `CURRENT_TIMESTAMP` | Fecha de respuesta |
| `datos_documento` | `JSONB` | NOT NULL, CHECK `jsonb_typeof = 'object'` | Calificaciones y comentarios |

**Propósito:** almacenamiento documental flexible de evaluaciones ciudadanas
anónimas (Ley N° 21.719). No referencia a `usuario`.

**Estructura sugerida de `datos_documento`:**

```json
{
  "trato": 7,
  "tiempo_espera": 5,
  "calidad": 6,
  "comentario": "texto libre"
}
```

**Índices:** GIN sobre `datos_documento` para consultas de métricas y
analítica.

---

## 7. `password_reset_token`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_token` | `BIGSERIAL` | PK | Identificador del token |
| `id_usuario` | `INT` | FK → `usuario`, `ON DELETE CASCADE` | Usuario que pidió el cambio |
| `token_hash` | `VARCHAR(64)` | UNIQUE, NOT NULL | SHA-256 del token enviado por correo |
| `expires_at` | `TIMESTAMPTZ` | NOT NULL | Momento en que vence el enlace |
| `used_at` | `TIMESTAMPTZ` | — | Se marca al usarlo o al invalidarlo |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `CURRENT_TIMESTAMP` | Fecha de emisión |
| `ip_origen` | `INET` | — | IP desde la que se solicitó |

**Propósito:** soportar la recuperación de contraseña con enlaces de un solo
uso. Nunca se almacena el token en claro: solo su hash SHA-256. Un pedido nuevo
invalida los enlaces anteriores del mismo usuario. El token vence según
`PASSWORD_RESET_EXPIRE_MINUTES` (30 minutos por defecto).

---

## 8. `intento_login`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id_intento` | `BIGSERIAL` | PK | Identificador del intento |
| `email_hash` | `VARCHAR(64)` | NOT NULL | SHA-256 del correo normalizado (nunca el correo en claro) |
| `ip_origen` | `INET` | — | IP desde la que se intentó el login |
| `exitoso` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Resultado del intento |
| `fecha` | `TIMESTAMPTZ` | NOT NULL, DEFAULT `CURRENT_TIMESTAMP` | Momento del intento |

**Propósito:** mitigar fuerza bruta en `/api/v1/auth/login`. El login bloquea
temporalmente por correo y por IP cuando se superan los umbrales configurados
(`LOGIN_MAX_INTENTOS_EMAIL`, `LOGIN_MAX_INTENTOS_IP`, `LOGIN_VENTANA_MINUTOS`).
No guarda datos personales en claro y purga los registros más antiguos que
`LOGIN_RETENCION_HORAS`. Un umbral en `0` desactiva esa dimensión.

---

## Zona horaria y vistas de lectura

Las columnas de fecha y hora (`fecha_respuesta`, `timestamp`, etc.) son
`TIMESTAMPTZ` y guardan los instantes en **UTC**. Ese es el valor correcto:
conserva el momento exacto y no se rompe con el cambio de horario de verano.
La aplicación y las exportaciones los convierten a `America/Santiago` para
mostrarlos.

El Table Editor de Supabase siempre muestra `TIMESTAMPTZ` en UTC. Para
inspeccionar los datos en hora de Chile sin modificar las tablas, la migración
`f9a0b1c2d3e4` crea estas vistas de solo lectura:

| Vista | Columna en hora Chile |
|---|---|
| `requerimientos_hora_chile` | `fecha_respuesta_chile` |
| `auditoria_hora_chile` | `timestamp_chile` |
| `encuestas_hora_chile` | `fecha_respuesta_chile` |

Las tablas base siguen siendo la fuente de verdad y permanecen en UTC.

---

## Reglas de integridad transversales

1. **Claves primarias** en las 8 entidades.
2. **Claves foráneas** con `ON DELETE RESTRICT` por defecto; auditoría usa
   `SET NULL` para preservar el historial.
3. **UNIQUE** en `rol.nombre_rol`, `usuario.rut`, `usuario.email`,
   `requerimiento_oirs.codigo_seguimiento` y `password_reset_token.token_hash`.
4. **CHECK** en `requerimiento_oirs.estado` y en el tipo de `datos_documento`.
5. **Índices** en todas las FK y en `(estado, fecha_ingreso)` para reportes
   consolidados por centro.
6. **Append-only** en auditoría mediante trigger.
7. **Aislamiento por sede** garantizado en la capa de aplicación (RBAC); puede
   reforzarse con RLS en el futuro.
