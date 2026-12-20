from pydantic import BaseModel


class ClavesPush(BaseModel):
    """Las claves de cifrado que da el navegador."""
    p256dh: str
    auth: str


class PeticionSuscripcion(BaseModel):
    """Lo que manda Angular cuando el usuario permite las notificaciones."""
    endpoint: str
    keys: ClavesPush


class RespuestaRecordatorio(BaseModel):
    """Lo que devuelve la API cuando se toca una notificación: el texto y su voz."""
    mensaje: str
    audio_base64: str