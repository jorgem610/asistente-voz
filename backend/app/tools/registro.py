import json

from app.tools.citas import apuntar_cita, cancelar_cita, validar_cita, ver_mis_citas
from app.tools.recordatorios import crear_recordatorio

FUNCIONES = {
    "apuntar_cita": apuntar_cita,
    "ver_mis_citas": ver_mis_citas,
    "cancelar_cita": cancelar_cita,
    "crear_recordatorio": crear_recordatorio,
}

VALIDADORES = {
    "apuntar_cita": validar_cita,
}


def ejecutar_tool(nombre: str, argumentos_json: str) -> str:
    """Ejecuta la tool que pide el LLM y devuelve el resultado en JSON."""
    funcion = FUNCIONES.get(nombre)
    if funcion is None:
        resultado = {"ok": False, "mensaje": f"La tool '{nombre}' no existe."}
        return json.dumps(resultado, ensure_ascii=False)

    try:
        argumentos = json.loads(argumentos_json or "{}")
        resultado = funcion(**argumentos)
    except (json.JSONDecodeError, TypeError) as error:
        resultado = {"ok": False, "mensaje": f"Error al ejecutar la tool: {error}"}

    return json.dumps(resultado, ensure_ascii=False)


def validar_tool(nombre: str, argumentos_json: str) -> str | None:
    """Comprueba si una tool se puede ejecutar. Devuelve el error, o None si está bien."""
    validador = VALIDADORES.get(nombre)
    if validador is None:
        return None

    try:
        argumentos = json.loads(argumentos_json or "{}")
        return validador(**argumentos)
    except (json.JSONDecodeError, TypeError) as error:
        return f"Datos no válidos: {error}"