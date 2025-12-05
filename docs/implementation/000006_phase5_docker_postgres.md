# Implementación Fase 5: Docker y PostgreSQL

**ID:** 000006  
**Plan relacionado:** [000001_reminders_app_plan.md](../plan/000001_reminders_app_plan.md)  
**Fecha:** 2025-12-05  
**Estado:** Completado

---

## Objetivo

Configurar la infraestructura de Docker con PostgreSQL como base de datos compartida para los backends de FastAPI y Ash/Elixir.

---

## Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Compose                        │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │ api-fastapi │  │   api-ash   │  │    postgres     │  │
│  │   :8000     │  │    :4000    │  │     :5432       │  │
│  └──────┬──────┘  └──────┬──────┘  └────────┬────────┘  │
│         │                │                   │          │
│         └────────────────┴───────────────────┘          │
│                          │                              │
│              ┌───────────┴───────────┐                  │
│              │   reminders_db        │                  │
│              │  ├─ fastapi_schema    │                  │
│              │  └─ ash_schema        │                  │
│              └───────────────────────┘                  │
└─────────────────────────────────────────────────────────┘
```

---

## Checklist de Implementación

### 5.1 PostgreSQL
- [x] Crear `docker-compose.yml` con servicio postgres
- [x] Crear `init-db.sql` para esquemas separados
- [x] Levantar servicio con `docker-compose up -d`
- [x] Verificar conexión a PostgreSQL
- [x] Verificar esquemas creados (fastapi_schema, ash_schema)

### 5.2 Integración con Backends
- [x] Configurar conexión en FastAPI (`config.py`) - ya configurado
- [ ] Configurar conexión en Ash (`dev.exs`) - pendiente
- [ ] Probar migraciones en ambos backends

---

## Archivos Creados

### docker-compose.yml

```yaml
services:
  postgres:
    image: postgres:16-alpine
    container_name: reminders-db
    environment:
      POSTGRES_USER: reminders
      POSTGRES_PASSWORD: reminders_secret
      POSTGRES_DB: reminders_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init-db.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U reminders"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
```

### init-db.sql

```sql
CREATE SCHEMA IF NOT EXISTS fastapi_schema;
CREATE SCHEMA IF NOT EXISTS ash_schema;

GRANT ALL ON SCHEMA fastapi_schema TO reminders;
GRANT ALL ON SCHEMA ash_schema TO reminders;
```

---

## Verificación

```bash
$ docker exec reminders-db psql -U reminders -d reminders_db -c "\dn"

          List of schemas
      Name      |       Owner
----------------+-------------------
 ash_schema     | reminders
 fastapi_schema | reminders
 public         | pg_database_owner
(3 rows)
```

---

## Variables de Entorno

| Variable | FastAPI | Ash/Elixir |
|----------|---------|------------|
| URL | `postgresql+asyncpg://reminders:reminders_secret@localhost:5432/reminders_db` | `ecto://reminders:reminders_secret@localhost:5432/reminders_db` |
| Schema | `fastapi_schema` | `ash_schema` |
| Puerto | 5432 | 5432 |

---

## Comandos Útiles

```bash
# Levantar PostgreSQL
docker-compose up -d postgres

# Ver logs
docker-compose logs -f postgres

# Verificar esquemas
docker exec reminders-db psql -U reminders -d reminders_db -c "\dn"

# Detener servicios
docker-compose down
```

---

## Archivos Creados/Modificados

| Archivo | Descripción | Commit |
|---------|-------------|--------|
| `docker-compose.yml` | Definición de servicios | `d36d7cc` |
| `init-db.sql` | Script de inicialización DB | `d36d7cc` |

---

## Resultado

**Estado final:** Completado  
**Container:** `reminders-db` corriendo en puerto 5432  
**Siguiente fase:** Continuar con Ash/Elixir ([000004_phase4_ash_elixir.md](./000004_phase4_ash_elixir.md))
