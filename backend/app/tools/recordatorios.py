from datetime import timedelta

from sqlmodel import Session

from app.db import engine
from app.models.cita import Cita
from app.models.recordatorio import Recordatorio
from app.utils.tiempo import ZONA, ahora


def crear_recordatorio(cita_id: int, minutos_antes: int) -> dict:
    """Programa un aviso unas horas antes de una cita."""
    with Session(engine) as db:
        cita = db.get(Cita, cita_id)
        if cita is None:
            return {"ok": False, "mensaje": f"No existe ninguna cita con el id {cita_id}."}

        enviar_en = cita.fecha_hora - timedelta(minutes=minutos_antes)
        if enviar_en <= ahora():
            return {"ok": False, "mensaje": "Ya es demasiado tarde para avisar con tanta antelación."}

        hora_cita = cita.fecha_hora.astimezone(ZONA)
        dias = (hora_cita.date() - enviar_en.astimezone(ZONA).date()).days
        cuando = {0: "hoy", 1: "mañana"}.get(dias, f"el día {hora_cita.day}")

        mensaje = f"Te recuerdo que {cuando} a las {hora_cita:%H:%M} tienes cita de {cita.especialidad}."

        db.add(Recordatorio(cita_id=cita_id, enviar_en=enviar_en, mensaje=mensaje))
        db.commit()

        return {"ok": True, "mensaje": f"Recordatorio programado: avisaré {minutos_antes} minutos antes."}