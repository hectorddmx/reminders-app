from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import nodes_router

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="API para gestión de recordatorios con estructura de árbol",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(nodes_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "Reminders API", "version": "0.1.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
