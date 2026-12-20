from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.asistente import router as asistente_router
from app.config import settings
from app.db import crear_tablas  # 👈 nuevo


@asynccontextmanager  # 👈 nuevo
async def lifespan(app: FastAPI):
    """Lo que se hace al arrancar y al apagar el servidor."""
    crear_tablas()
    yield


app = FastAPI(title="Asistente de voz", version="0.1.0", lifespan=lifespan)  # 👈 nuevo

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origenes,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(asistente_router)


@app.get("/salud")
def salud() -> dict:
    """Comprueba que el servidor está funcionando."""
    return {"estado": "ok"}