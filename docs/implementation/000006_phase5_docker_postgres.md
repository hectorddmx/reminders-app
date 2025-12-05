# Implementación Fase 5: Docker y PostgreSQL

**ID:** 000006  
**Plan relacionado:** [000001_reminders_app_plan.md](../plan/000001_reminders_app_plan.md)  
**Fecha:** 2025-12-05  
**Estado:** En progreso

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
- [ ] Crear `docker-compose.yml` con servicio postgres
- [ ] Crear `init-db.sql` para esquemas separados
- [ ] Verificar conexión a PostgreSQL
- [ ] Levantar servicio con `docker-compose up -d`

### 5.2 Integración con Backends
- [ ] Configurar conexión en FastAPI (`config.py`)
- [ ] Configurar conexión en Ash (`dev.exs`)
- [ ] Probar migraciones en ambos backends

---

## Archivos a Crear

### docker-compose.yml

```yaml
version: '3.8'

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
-- Crear esquemas separados para cada API
CREATE SCHEMA IF NOT EXISTS fastapi_schema;
CREATE SCHEMA IF NOT EXISTS ash_schema;

-- Otorgar permisos
GRANT ALL ON SCHEMA fastapi_schema TO reminders;
GRANT ALL ON SCHEMA ash_schema TO reminders;
```

---

## Variables de Entorno

| Variable | FastAPI | Ash/Elixir |
|----------|---------|------------|
| URL | `postgresql+asyncpg://reminders:reminders_secret@localhost:5432/reminders_db` | `ecto://reminders:reminders_secret@localhost:5432/reminders_db` |
| Schema | `fastapi_schema` | `ash_schema` |
| Puerto | 5432 | 5432 |

---

## Comandos

```bash
# Levantar solo PostgreSQL
docker-compose up -d postgres

# Ver logs
docker-compose logs -f postgres

# Verificar conexión
docker-compose exec postgres psql -U reminders -d reminders_db -c "\dn"

# Detener servicios
docker-compose down

# Limpiar volúmenes (CUIDADO: borra datos)
docker-compose down -v
```

---

## Dependencias

- Docker Desktop instalado
- docker-compose disponible

```bash
# Verificar instalación
docker --version
docker-compose --version
```

---

## Archivos Creados/Modificados

| Archivo | Descripción | Commit |
|---------|-------------|--------|
| `docker-compose.yml` | Definición de servicios | pendiente |
| `init-db.sql` | Script de inicialización DB | pendiente |

---

## Notas

- PostgreSQL debe estar corriendo antes de instalar dependencias de Ash (ash_postgres)
- Los esquemas separados permiten que ambas APIs usen la misma base de datos sin conflictos
- El healthcheck asegura que otros servicios esperen a que PostgreSQL esté listo

---

## Resultado

**Estado final:** Pendiente  
**Siguiente fase:** Continuar con Ash/Elixir ([000004_phase4_ash_elixir.md](./000004_phase4_ash_elixir.md))
