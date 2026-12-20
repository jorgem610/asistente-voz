from datetime import datetime

from sqlmodel import Field, SQLModel

from app.utils.tiempo import ahora


class Cita(SQLModel, table=True):
    """Una cita de la agenda."""

    __tablename__ = "citas"

    id: int | None = Field(default=None, primary_key=True)
    especialidad: str = Field(max_length=100)
    fecha_hora: datetime = Field(index=True)
    creada_en: datetime = Field(default_factory=ahora)