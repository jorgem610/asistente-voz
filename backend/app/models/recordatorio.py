from datetime import datetime

from sqlmodel import Field, SQLModel

from app.utils.tiempo import ahora


class Recordatorio(SQLModel, table=True):
    """Un aviso que hay que enviar antes de una cita."""

    __tablename__ = "recordatorios"

    id: int | None = Field(default=None, primary_key=True)
    cita_id: int = Field(foreign_key="citas.id", ondelete="CASCADE")
    enviar_en: datetime = Field(index=True)
    mensaje: str = Field(max_length=200)
    enviado: bool = Field(default=False, index=True)
    creada_en: datetime = Field(default_factory=ahora)