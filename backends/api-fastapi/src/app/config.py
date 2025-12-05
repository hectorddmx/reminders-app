from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Reminders API"
    database_url: str = (
        "postgresql+asyncpg://reminders:reminders_secret@localhost:5432/reminders_db"
    )
    database_schema: str = "fastapi_schema"

    class Config:
        env_file = ".env"


settings = Settings()
