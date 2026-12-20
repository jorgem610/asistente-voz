from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings


def ahora() -> datetime:
    """Fecha y hora actual en la zona horaria del usuario (por defecto, Madrid)."""
    return datetime.now(ZoneInfo(settings.zona_horaria)).replace(tzinfo=None)