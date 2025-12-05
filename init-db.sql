-- Crear esquemas separados para cada API
CREATE SCHEMA IF NOT EXISTS fastapi_schema;
CREATE SCHEMA IF NOT EXISTS ash_schema;

-- Otorgar permisos al usuario
GRANT ALL ON SCHEMA fastapi_schema TO reminders;
GRANT ALL ON SCHEMA ash_schema TO reminders;

-- Mensaje de confirmación
DO $$
BEGIN
    RAISE NOTICE 'Schemas created: fastapi_schema, ash_schema';
END $$;
