# Plan de Proyecto: Aplicación de Recordatorios con Vista de Árbol

**Fecha:** 2025-12-05

---

## Resumen del Proyecto

Aplicación multiplataforma (macOS/iOS/Android) para gestionar recordatorios con una interfaz visual de árbol similar a Workflow, donde se pueden crear nodos organizados por fechas.

---

## Arquitectura General

```
monorepo/
├── docs-plan/
│   └── 251205_plan.md
├── backends/
│   ├── api-fastapi/          # Backend Python con FastAPI + UV
│   └── api-ash/              # Backend Elixir con Ash Framework
├── frontend/
│   └── twist-app/            # App móvil con Tauri (cross-platform)
├── docker-compose.yml
└── Dockerfile(s)
```

---

## Fase 1: Configuración del Entorno de Desarrollo

### 1.1 Instalación de Homebrew
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 1.2 Instalación de Mise (gestor de runtimes)
```bash
brew install mise
```

**Documentación:** https://mise.jdx.dev/getting-started.html

### 1.3 Configuración de Mise para el proyecto
Crear archivo `.mise.toml` en la raíz del monorepo:
```toml
[tools]
python = "3.12"
elixir = "1.16"
erlang = "26"
node = "20"
rust = "latest"

[env]
PROJECT_NAME = "reminders-app"
```

---

## Fase 2: Frontend con Tauri

### 2.1 Instalación de Tauri CLI via Mise
```bash
mise use rust@latest
cargo install create-tauri-app
cargo install tauri-cli
```

**Documentación Tauri:** https://tauri.app/start/

### 2.2 Crear proyecto Tauri cross-platform
```bash
cd frontend/
cargo create-tauri-app twist-app
# Seleccionar: TypeScript + React/Vue/Svelte
# Habilitar: iOS y Android targets
```

### 2.3 Configuración iOS/Android
```bash
cd twist-app/
tauri ios init
tauri android init
```

### 2.4 Vista de Árbol (Workflow-like)
- Implementar componente de nodos con drag & drop
- Estructura de datos tipo árbol para fechas/recordatorios
- Librerías sugeridas:
  - React Flow (si usamos React)
  - Vue Flow (si usamos Vue)
  - D3.js para renderizado custom

---

## Fase 3: Backend FastAPI (Python)

### 3.1 Instalación de UV via Mise
```bash
mise use python@3.12
pip install uv
# O directamente:
mise plugins install uv
mise use uv@latest
```

**Documentación FastAPI:** https://fastapi.tiangolo.com/
**Documentación UV:** https://docs.astral.sh/uv/

### 3.2 Crear proyecto FastAPI
```bash
cd backends/
mkdir api-fastapi && cd api-fastapi
uv init
uv add fastapi uvicorn sqlalchemy asyncpg alembic
```

### 3.3 Estructura del proyecto FastAPI
```
api-fastapi/
├── pyproject.toml
├── uv.lock
├── src/
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── models/
│       │   └── reminder.py
│       ├── schemas/
│       │   └── reminder.py
│       ├── routers/
│       │   └── reminders.py
│       └── database.py
└── alembic/
    └── versions/
```

### 3.4 Ejecutar con UV
```bash
uv run uvicorn app.main:app --reload --port 8000
```

---

## Fase 4: Backend Ash/Elixir

### 4.1 Instalación de Elixir via Mise
```bash
mise use erlang@26
mise use elixir@1.16
```

### 4.2 Instalación de Ash CLI
```bash
mix archive.install hex igniter_new
mix igniter.new api_ash --install ash,ash_postgres,ash_json_api
```

**Documentación Ash:** https://hexdocs.pm/ash/get-started.html

### 4.3 Estructura del proyecto Ash
```
api-ash/
├── mix.exs
├── config/
├── lib/
│   └── api_ash/
│       ├── application.ex
│       ├── repo.ex
│       └── resources/
│           └── reminder.ex
└── priv/
    └── repo/migrations/
```

### 4.4 Ejecutar servidor Ash
```bash
mix phx.server
# Puerto default: 4000
```

---

## Fase 5: Docker y PostgreSQL

### 5.1 docker-compose.yml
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

  api-fastapi:
    build:
      context: ./backends/api-fastapi
      dockerfile: Dockerfile
    container_name: api-fastapi
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://reminders:reminders_secret@postgres:5432/reminders_db
      SCHEMA: fastapi_schema
    depends_on:
      postgres:
        condition: service_healthy

  api-ash:
    build:
      context: ./backends/api-ash
      dockerfile: Dockerfile
    container_name: api-ash
    ports:
      - "4000:4000"
    environment:
      DATABASE_URL: ecto://reminders:reminders_secret@postgres:5432/reminders_db
      SCHEMA: ash_schema
    depends_on:
      postgres:
        condition: service_healthy

volumes:
  postgres_data:
```

### 5.2 init-db.sql (esquemas separados)
```sql
CREATE SCHEMA IF NOT EXISTS fastapi_schema;
CREATE SCHEMA IF NOT EXISTS ash_schema;

GRANT ALL ON SCHEMA fastapi_schema TO reminders;
GRANT ALL ON SCHEMA ash_schema TO reminders;
```

### 5.3 Dockerfile para FastAPI
```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Instalar UV
RUN pip install uv

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY src/ ./src/

EXPOSE 8000
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 5.4 Dockerfile para Ash/Elixir
```dockerfile
FROM elixir:1.16-alpine AS builder

RUN apk add --no-cache build-base git

WORKDIR /app

COPY mix.exs mix.lock ./
RUN mix local.hex --force && mix local.rebar --force
RUN mix deps.get --only prod

COPY config config
COPY lib lib
COPY priv priv

ENV MIX_ENV=prod
RUN mix compile
RUN mix release

FROM alpine:3.19 AS runner

RUN apk add --no-cache libstdc++ openssl ncurses-libs

WORKDIR /app

COPY --from=builder /app/_build/prod/rel/api_ash ./

EXPOSE 4000
CMD ["bin/api_ash", "start"]
```

---

## Fase 6: Modelo de Datos (Recordatorios con Árbol)

### 6.1 Esquema de la base de datos
```sql
-- Tabla de nodos (estructura de árbol)
CREATE TABLE nodes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    parent_id UUID REFERENCES nodes(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    node_type VARCHAR(50) NOT NULL, -- 'root', 'date', 'reminder'
    scheduled_date DATE,
    scheduled_time TIME,
    is_completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para búsquedas eficientes
CREATE INDEX idx_nodes_parent ON nodes(parent_id);
CREATE INDEX idx_nodes_date ON nodes(scheduled_date);
CREATE INDEX idx_nodes_type ON nodes(node_type);
```

### 6.2 Estructura visual del árbol
```
[Raíz]
├── [2025-12-05]
│   ├── Recordatorio 1 (09:00)
│   ├── Recordatorio 2 (14:30)
│   └── [Sub-grupo]
│       └── Recordatorio 3
├── [2025-12-06]
│   └── Recordatorio 4
└── [Sin fecha]
    └── Recordatorio pendiente
```

---

## Fase 7: Funcionalidades de Alertas

### 7.1 Notificaciones locales (Tauri)
- Usar plugin `tauri-plugin-notification`
- Programar alertas basadas en `scheduled_time`

### 7.2 Sistema de alertas en backend
- Cron job o scheduler para verificar recordatorios próximos
- WebSocket para push notifications en tiempo real

---

## Checklist de Implementación

- [ ] Configurar Homebrew
- [ ] Instalar Mise
- [ ] Configurar `.mise.toml`
- [ ] Crear estructura de monorepo
- [ ] Inicializar proyecto Tauri
- [ ] Configurar targets iOS/Android en Tauri
- [ ] Crear proyecto FastAPI con UV
- [ ] Crear proyecto Ash con Igniter
- [ ] Configurar Docker Compose
- [ ] Crear Dockerfiles
- [ ] Diseñar esquema de base de datos
- [ ] Implementar CRUD de nodos/recordatorios
- [ ] Implementar vista de árbol en frontend
- [ ] Configurar sistema de notificaciones

---

## Referencias y Documentación

| Herramienta | Documentación |
|-------------|---------------|
| Mise | https://mise.jdx.dev/ |
| Tauri | https://tauri.app/start/ |
| Tauri Mobile | https://tauri.app/develop/calling-rust/#mobile |
| FastAPI | https://fastapi.tiangolo.com/ |
| UV (Python) | https://docs.astral.sh/uv/ |
| Ash Framework | https://hexdocs.pm/ash/get-started.html |
| Ash Postgres | https://hexdocs.pm/ash_postgres/ |

---

## Notas Adicionales

- **Pendiente:** Revisar captura de pantalla del usuario para ajustar diseño de la vista de árbol
- **Consideración:** Evaluar si usar SQLite local para modo offline en la app móvil
- **Futuro:** Sincronización entre dispositivos vía backend
