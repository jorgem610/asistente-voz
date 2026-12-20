from sqlmodel import Session, select

from app.db import engine
from app.models.cita import Cita
from app.utils.tiempo import a_texto_local, ahora, crear_fecha_hora


def _cita_a_dict(cita: Cita) -> dict:
    """Prepara una cita para el LLM, con la hora en horario de España."""
    return {
        "id": cita.id,
        "especialidad": cita.especialidad,
        "fecha_hora": a_texto_local(cita.fecha_hora),
    }


def validar_cita(especialidad: str, fecha: str, hora: str) -> str | None:
    """Comprueba si se puede apuntar la cita. Devuelve el error, o None si todo está bien."""
    try:
        fecha_hora = crear_fecha_hora(fecha, hora)
    except ValueError:
        return "La fecha o la hora no tienen un formato válido."

    if fecha_hora < ahora():
        return "No se puede apuntar una cita en el pasado."

    with Session(engine) as db:
        ocupada = db.exec(select(Cita).where(Cita.fecha_hora == fecha_hora)).first()

    if ocupada:
        return f"Ya tiene una cita de {ocupada.especialidad} a esa misma hora."

    return None


def apuntar_cita(especialidad: str, fecha: str, hora: str) -> dict:
    """Apunta una cita en la agenda. Fecha en formato AAAA-MM-DD y hora en HH:MM."""
    error = validar_cita(especialidad, fecha, hora)
    if error:
        return {"ok": False, "mensaje": error}

    cita = Cita(especialidad=especialidad, fecha_hora=crear_fecha_hora(fecha, hora))

    with Session(engine) as db:
        db.add(cita)
        db.commit()
        db.refresh(cita)
        datos = _cita_a_dict(cita)

    return {
        "ok": True,
        "mensaje": f"Cita de {especialidad} apuntada para el {fecha} a las {hora}.",
        "cita": datos,
    }


def ver_mis_citas() -> dict:
    """Devuelve las citas que todavía no han pasado, ordenadas por fecha."""
    with Session(engine) as db:
        proximas = db.exec(
            select(Cita)
            .where(Cita.fecha_hora >= ahora())
            .order_by(Cita.fecha_hora)
        ).all()
        citas = [_cita_a_dict(cita) for cita in proximas]

    if not citas:
        return {"ok": True, "mensaje": "No tienes ninguna cita pendiente.", "citas": []}

    return {
        "ok": True,
        "mensaje": f"Tienes {len(citas)} cita(s) pendiente(s).",
        "citas": citas,
    }


def cancelar_cita(cita_id: int) -> dict:
    """Borra de la agenda la cita con ese id."""
    with Session(engine) as db:
        cita = db.get(Cita, cita_id)
        if cita is None:
            return {"ok": False, "mensaje": f"No existe ninguna cita con el id {cita_id}."}

        especialidad = cita.especialidad
        db.delete(cita)
        db.commit()

    return {"ok": True, "mensaje": f"Cita de {especialidad} borrada de la agenda."}