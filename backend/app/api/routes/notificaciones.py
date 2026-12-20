import base64
import secrets

from fastapi import APIRouter, Header, HTTPException
from sqlmodel import Session, select

from app.config import settings
from app.db import engine
from app.models.recordatorio import Recordatorio
from app.models.suscripcion import Suscripcion
from app.schemas.notificaciones import PeticionSuscripcion, RespuestaRecordatorio
from app.services.notificaciones import enviar_push
from app.services.tts import sintetizar_voz
from app.utils.tiempo import ahora

router = APIRouter(prefix="/api", tags=["notificaciones"])


@router.get("/notificaciones/clave")
def obtener_clave_publica() -> dict:
    """Devuelve la clave pública VAPID para que Angular pueda suscribirse."""
    return {"clave": settings.vapid_public_key}


@router.post("/notificaciones/suscribir", status_code=201)
def suscribir(peticion: PeticionSuscripcion) -> dict:
    """Guarda el móvil que ha dado permiso para recibir notificaciones."""
    with Session(engine) as db:
        existente = db.exec(
            select(Suscripcion).where(Suscripcion.endpoint == peticion.endpoint)
        ).first()

        if existente:
            existente.p256dh = peticion.keys.p256dh
            existente.auth = peticion.keys.auth
            db.add(existente)
        else:
            db.add(Suscripcion(
                endpoint=peticion.endpoint,
                p256dh=peticion.keys.p256dh,
                auth=peticion.keys.auth,
            ))

        db.commit()

    return {"ok": True}


@router.get("/recordatorios/{recordatorio_id}", response_model=RespuestaRecordatorio)
async def leer_recordatorio(recordatorio_id: int) -> RespuestaRecordatorio:
    """Devuelve el texto de un recordatorio y su audio, para decirlo en voz alta."""
    with Session(engine) as db:
        recordatorio = db.get(Recordatorio, recordatorio_id)

    if recordatorio is None:
        raise HTTPException(status_code=404, detail="Recordatorio no encontrado.")

    audio = await sintetizar_voz(recordatorio.mensaje)

    return RespuestaRecordatorio(
        mensaje=recordatorio.mensaje,
        audio_base64=base64.b64encode(audio).decode("utf-8"),
    )


@router.post("/recordatorios/revisar")
def revisar_recordatorios(x_cron_token: str = Header()) -> dict:
    """Envía los recordatorios que ya tocan. Lo llama cron-job.org cada 5 minutos."""
    if not secrets.compare_digest(x_cron_token, settings.cron_token):
        raise HTTPException(status_code=401, detail="No autorizado.")

    with Session(engine) as db:
        pendientes = db.exec(
            select(Recordatorio).where(
                Recordatorio.enviado == False,  # noqa: E712
                Recordatorio.enviar_en <= ahora(),
            )
        ).all()
        suscripciones = list(db.exec(select(Suscripcion)).all())

        for recordatorio in pendientes:
            for suscripcion in list(suscripciones):
                estado = enviar_push(
                    suscripcion,
                    titulo="Asistente",
                    cuerpo="Toca para escuchar tu recordatorio",
                    url=f"/?recordatorio={recordatorio.id}",
                )
                if estado == "caducada":
                    db.delete(suscripcion)
                    suscripciones.remove(suscripcion)

            recordatorio.enviado = True
            db.add(recordatorio)

        db.commit()

    return {"enviados": len(pendientes)}