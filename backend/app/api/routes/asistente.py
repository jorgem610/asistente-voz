import base64

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.schemas.asistente import PeticionTexto, RespuestaAsistente
from app.services.llm import conversar
from app.services.sesiones import obtener_sesion
from app.services.stt import transcribir_audio
from app.services.tts import sintetizar_voz

router = APIRouter(prefix="/api", tags=["asistente"])


async def responder(texto_usuario: str, sesion_id: str | None) -> RespuestaAsistente:
    """Pasa el texto al asistente, convierte su respuesta en voz y lo devuelve todo junto."""
    sesion_id, sesion = obtener_sesion(sesion_id)

    respuesta = await run_in_threadpool(conversar, texto_usuario, sesion)
    if not respuesta:
        respuesta = "Perdona, no te he entendido. ¿Me lo repites?"

    audio = await sintetizar_voz(respuesta)

    return RespuestaAsistente(
        sesion_id=sesion_id,
        texto_usuario=texto_usuario,
        respuesta=respuesta,
        audio_base64=base64.b64encode(audio).decode("utf-8"),
    )

@router.post("/texto", response_model=RespuestaAsistente)
async def hablar_por_texto(peticion: PeticionTexto) -> RespuestaAsistente:
    """El usuario escribe un mensaje y el asistente le responde con texto y voz."""
    return await responder(peticion.texto.strip(), peticion.sesion_id)

@router.post("/voz", response_model=RespuestaAsistente)
async def hablar_por_voz(
    audio: UploadFile = File(...),
    sesion_id: str | None = Form(None),
) -> RespuestaAsistente:
    """El usuario manda un audio y el asistente le responde con texto y voz."""
    contenido = await audio.read()
    if not contenido:
        raise HTTPException(status_code=400, detail="El audio está vacío.")

    nombre = audio.filename or "audio.webm"
    texto = await run_in_threadpool(transcribir_audio, contenido, nombre)
    if not texto:
        raise HTTPException(status_code=422, detail="No se ha entendido nada en el audio.")

    return await responder(texto, sesion_id)