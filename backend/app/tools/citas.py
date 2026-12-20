from datetime import datetime

CITAS: list[dict] = []

def apuntar_cita(especialidad: str, fecha: str, hora: str) -> dict:
    """Apunta una cita en la agenda. Fecha en formato AAAA-MM-DD y hora en HH:MM."""
    error = validar_cita(especialidad, fecha, hora)
    if error:
        return {"ok": False, "mensaje": error}

    fecha_hora = datetime.strptime(f"{fecha} {hora}", "%Y-%m-%d %H:%M")
    cita = {
        "id": len(CITAS) + 1,
        "especialidad": especialidad,
        "fecha_hora": fecha_hora.isoformat(),
    }
    CITAS.append(cita)

    return {
        "ok": True,
        "mensaje": f"Cita de {especialidad} apuntada para el {fecha} a las {hora}.",
        "cita": cita,
    }

def ver_mis_citas() -> dict:
    """Devuelve las citas reservadas que todavía no han pasado."""
    ahora = datetime.now()
    proximas = [
        cita for cita in CITAS
        if datetime.fromisoformat(cita["fecha_hora"]) >= ahora
    ]

    if not proximas:
        return {"ok": True, "mensaje": "No tienes ninguna cita pendiente.", "citas": []}

    return {
        "ok": True,
        "mensaje": f"Tienes {len(proximas)} cita(s) pendiente(s).",
        "citas": proximas,
    }

def cancelar_cita(cita_id: int) -> dict:
    """Borra de la agenda la cita con ese id."""
    for cita in CITAS:
        if cita["id"] == cita_id:
            CITAS.remove(cita)
            return {
                "ok": True,
                "mensaje": f"Cita de {cita['especialidad']} borrada de la agenda.",
            }

    return {"ok": False, "mensaje": f"No existe ninguna cita con el id {cita_id}."}

def validar_cita(especialidad: str, fecha: str, hora: str) -> str | None:
    """Comprueba si se puede apuntar la cita. Devuelve el error, o None si todo está bien."""
    try:
        fecha_hora = datetime.strptime(f"{fecha} {hora}", "%Y-%m-%d %H:%M")
    except ValueError:
        return "La fecha o la hora no tienen un formato válido."

    if fecha_hora < datetime.now():
        return "No se puede apuntar una cita en el pasado."

    for cita in CITAS:
        if cita["fecha_hora"] == fecha_hora.isoformat():
            return f"Ya tiene una cita de {cita['especialidad']} a esa misma hora."

    return None