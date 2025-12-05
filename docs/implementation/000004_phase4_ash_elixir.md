# Implementación Fase 4: Backend Ash/Elixir

**ID:** 000004  
**Plan relacionado:** [000001_reminders_app_plan.md](../plan/000001_reminders_app_plan.md)  
**Fecha:** 2025-12-05  
**Estado:** En progreso

---

## Objetivo

Crear el proyecto Elixir usando Ash Framework:
- Inicializar proyecto con Igniter
- Configurar Ash con PostgreSQL
- Crear recursos para nodos/recordatorios
- Exponer API JSON

---

## Checklist de Implementación

### 4.1 Inicialización del Proyecto
- [ ] Instalar igniter_new y phx_new archives
- [ ] Crear proyecto con `mix igniter.new`
- [ ] Instalar ash_postgres y ash_json_api

### 4.2 Configuración de Recursos
- [ ] Crear dominio Reminders
- [ ] Crear recurso Node
- [ ] Configurar acciones CRUD

### 4.3 Configuración de Base de Datos
- [ ] Configurar conexión a PostgreSQL
- [ ] Generar migraciones

---

## Comandos

```bash
# Instalar archives
mix archive.install hex igniter_new
mix archive.install hex phx_new

# Crear proyecto
cd backends/api-ash
mix igniter.new api_ash --install ash,ash_postgres,ash_json_api,ash_phoenix --with phx.new
```

---

## Estructura Final

```
backends/api-ash/
├── mix.exs
├── config/
│   ├── config.exs
│   ├── dev.exs
│   └── prod.exs
├── lib/
│   └── api_ash/
│       ├── application.ex
│       ├── repo.ex
│       └── reminders/
│           ├── reminders.ex (dominio)
│           └── node.ex (recurso)
└── priv/
    └── repo/migrations/
```

---

## Archivos Creados/Modificados

| Archivo | Descripción | Commit |
|---------|-------------|--------|
| `mix.exs` | Configuración del proyecto | pendiente |
| `lib/api_ash/reminders/` | Dominio y recursos | pendiente |

---

## Resultado

**Estado final:** Pendiente  
**Siguiente fase:** [000005_phase5_docker_postgres.md](./000005_phase5_docker_postgres.md)
