from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings

ZONA = ZoneInfo(settings.zona_horaria)


def ahora() -> datetime:
    """Fecha y hora actual en la zona horaria del usuario (por defecto, Madrid)."""
    return datetime.now(ZONA)


def crear_fecha_hora(fecha: str, hora: str) -> datetime:
    """Convierte '2026-12-24' y '10:30' en una fecha con la zona horaria del usuario."""
    return datetime.strptime(f"{fecha} {hora}", "%Y-%m-%d %H:%M").replace(tzinfo=ZONA)


def a_texto_local(fecha_hora: datetime) -> str:
    """Convierte una fecha a texto 'AAAA-MM-DD HH:MM' en la hora del usuario."""
    return fecha_hora.astimezone(ZONA).strftime("%Y-%m-%d %H:%M")