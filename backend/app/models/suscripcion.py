from datetime import datetime

from sqlmodel import Field, SQLModel

from app.utils.tiempo import ahora


class Suscripcion(SQLModel, table=True):
    """Un móvil que ha dado permiso para recibir notificaciones."""

    __tablename__ = "suscripciones"

    id: int | None = Field(default=None, primary_key=True)
    endpoint: str = Field(unique=True)
    p256dh: str
    auth: str
    creada_en: datetime = Field(default_factory=ahora)