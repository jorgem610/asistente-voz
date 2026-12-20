import uuid

from app.models.sesion import Sesion

# De momento en memoria. Más adelante, en una base de datos.
SESIONES: dict[str, Sesion] = {}


def obtener_sesion(sesion_id: str | None) -> tuple[str, Sesion]:
    """Devuelve la sesión con ese id, o crea una nueva si no existe."""
    if sesion_id and sesion_id in SESIONES:
        return sesion_id, SESIONES[sesion_id]

    nuevo_id = str(uuid.uuid4())
    SESIONES[nuevo_id] = Sesion()
    return nuevo_id, SESIONES[nuevo_id]