import edge_tts

from app.config import settings


async def sintetizar_voz(texto: str) -> bytes:
    """Convierte un texto en audio MP3 y lo devuelve en bytes."""
    comunicador = edge_tts.Communicate(
        texto,
        voice=settings.voz_tts,
        rate=settings.velocidad_tts,
    )

    audio = b""
    async for fragmento in comunicador.stream():
        if fragmento["type"] == "audio":
            audio += fragmento["data"]

    return audio