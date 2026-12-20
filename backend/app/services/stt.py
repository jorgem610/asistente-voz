from groq import Groq

from app.config import settings

cliente = Groq(api_key=settings.groq_api_key)

def transcribir_audio(contenido: bytes, nombre_archivo: str) -> str:
    """Recibe un audio en bytes y devuelve el texto que se dice en él."""
    respuesta = cliente.audio.transcriptions.create(
        file=(nombre_archivo, contenido),
        model=settings.modelo_stt,
        language=settings.idioma,
    )
    return respuesta.text.strip()