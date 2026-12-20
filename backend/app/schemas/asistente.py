from pydantic import BaseModel

class PeticionTexto(BaseModel):
    """Lo que manda Angular cuando el usuario escribe en vez de hablar."""
    texto: str
    sesion_id: str | None = None


class RespuestaAsistente(BaseModel):
    """Lo que devuelve la API a Angular."""
    sesion_id: str
    texto_usuario: str
    respuesta: str
    audio_base64: str