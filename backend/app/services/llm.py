import json

from groq import Groq

from app.config import settings
from app.models.sesion import AccionPendiente, Sesion
from app.services.confirmacion import NECESITAN_CONFIRMACION, es_afirmativa
from app.tools.definiciones import TOOLS
from app.tools.registro import ejecutar_tool, validar_tool
from app.utils.tiempo import ahora

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

cliente = Groq(api_key=settings.groq_api_key)


def crear_system_prompt() -> str:
    """Crea las instrucciones del asistente, con la fecha y hora de hoy."""
    ahora_mismo = ahora()
    dia_semana = DIAS[ahora_mismo.weekday()]

    return f"""Eres un asistente de voz que ayuda a personas mayores con su agenda de citas.

Hoy es {dia_semana}, {ahora_mismo.strftime('%Y-%m-%d')}. Son las {ahora_mismo.strftime('%H:%M')}.

Reglas:
- Tus respuestas se leerán en voz alta: usa 1 o 2 frases cortas y claras.
- No uses emojis, listas ni símbolos.
- Habla de tú, con amabilidad y paciencia.
- Di las fechas de forma natural: "el lunes 22 a las diez y media", nunca "2026-12-22 10:30".
- Si falta algún dato (tipo de cita, día u hora), pregúntalo antes de apuntar nada.
- No te inventes citas: usa siempre las herramientas.
- Justo después de apuntar una cita, pregunta si quiere que se la recuerdes y cuándo: el día antes o una hora antes.
- Si dice que sí pero no dice cuándo, avisa el día antes (1440 minutos).
"""


def llamar_llm(mensajes: list[dict]):
    """Manda la conversación al LLM y devuelve su respuesta."""
    respuesta = cliente.chat.completions.create(
        model=settings.modelo_llm,
        messages=mensajes,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0.3,
    )
    return respuesta.choices[0].message


def bucle_llm(sesion: Sesion) -> str:
    """Habla con el LLM y ejecuta las tools. Las que necesitan confirmación las deja pendientes."""
    historial = sesion.historial

    for _ in range(settings.max_vueltas):
        mensajes = [{"role": "system", "content": crear_system_prompt()}, *historial]
        mensaje = llamar_llm(mensajes)

        if not mensaje.tool_calls:
            respuesta = mensaje.content or ""
            historial.append({"role": "assistant", "content": respuesta})
            return respuesta

        historial.append({
            "role": "assistant",
            "content": mensaje.content,
            "tool_calls": [
                {
                    "id": llamada.id,
                    "type": "function",
                    "function": {
                        "name": llamada.function.name,
                        "arguments": llamada.function.arguments,
                    },
                }
                for llamada in mensaje.tool_calls
            ],
        })

        for llamada in mensaje.tool_calls:
            nombre = llamada.function.name
            argumentos = llamada.function.arguments

            if nombre in NECESITAN_CONFIRMACION:
                error = validar_tool(nombre, argumentos)

                if error:
                    resultado = json.dumps({"ok": False, "mensaje": error}, ensure_ascii=False)
                elif sesion.pendiente is None:
                    sesion.pendiente = AccionPendiente(llamada.id, nombre, argumentos)
                    aviso = "Todavía NO se ha hecho. Pregunta al usuario si lo confirma, repitiendo los datos."
                    resultado = json.dumps({"ok": False, "mensaje": aviso}, ensure_ascii=False)
                else:
                    aviso = "Ya hay otra acción esperando confirmación. Haz solo una cada vez."
                    resultado = json.dumps({"ok": False, "mensaje": aviso}, ensure_ascii=False)
            else:
                resultado = ejecutar_tool(nombre, argumentos)

            historial.append({"role": "tool", "tool_call_id": llamada.id, "content": resultado})

    respuesta = "Perdona, no he podido hacerlo. ¿Me lo puedes repetir?"
    historial.append({"role": "assistant", "content": respuesta})
    return respuesta


def conversar(texto_usuario: str, sesion: Sesion) -> str:
    """Puerta de entrada de cada mensaje: mira si había algo pendiente y luego llama al bucle."""
    sesion.historial.append({"role": "user", "content": texto_usuario})

    if sesion.pendiente:
        accion = sesion.pendiente
        sesion.pendiente = None

        if es_afirmativa(texto_usuario):
            resultado = ejecutar_tool(accion.nombre, accion.argumentos)
            id_confirmada = f"{accion.tool_call_id}_ok"

            sesion.historial.append({
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "id": id_confirmada,
                    "type": "function",
                    "function": {"name": accion.nombre, "arguments": accion.argumentos},
                }],
            })
            sesion.historial.append({
                "role": "tool",
                "tool_call_id": id_confirmada,
                "content": resultado,
            })

    return bucle_llm(sesion)