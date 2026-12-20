from sqlmodel import SQLModel, create_engine

from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)


def crear_tablas() -> None:
    """Crea en la base de datos las tablas que todavía no existan."""
    from app.models import cita, recordatorio, suscripcion  

    SQLModel.metadata.create_all(engine)