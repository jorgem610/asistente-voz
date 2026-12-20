TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "apuntar_cita",
            "description": (
                "Apunta una cita nueva en la agenda del usuario. "
                "Úsala cuando el usuario diga que tiene una cita (médico, dentista, etc.). "
                "Si dice 'mañana' o 'el jueves', conviértelo a una fecha AAAA-MM-DD."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "especialidad": {
                        "type": "string",
                        "description": "Tipo de cita. Ejemplo: médico de cabecera, dentista, análisis.",
                    },
                    "fecha": {
                        "type": "string",
                        "description": "Fecha en formato AAAA-MM-DD. Ejemplo: 2026-12-22",
                    },
                    "hora": {
                        "type": "string",
                        "description": "Hora en formato HH:MM (24 horas). Ejemplo: 10:30",
                    },
                },
                "required": ["especialidad", "fecha", "hora"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ver_mis_citas",
            "description": (
                "Devuelve las citas pendientes del usuario, con su id. "
                "Úsala cuando pregunte qué citas tiene, o antes de cancelar una para saber su id."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancelar_cita",
            "description": (
                "Borra una cita de la agenda usando su id. "
                "Si no sabes el id, llama antes a ver_mis_citas."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "cita_id": {
                        "type": "integer",
                        "description": "El id de la cita, sacado de ver_mis_citas.",
                    },
                },
                "required": ["cita_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "crear_recordatorio",
            "description": (
                "Programa un aviso al móvil del usuario antes de una cita. "
                "Úsala solo si el usuario ha dicho que sí quiere un recordatorio. "
                "Si no sabes el id de la cita, llama antes a ver_mis_citas."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "cita_id": {
                        "type": "integer",
                        "description": "El id de la cita, sacado de apuntar_cita o de ver_mis_citas.",
                    },
                    "minutos_antes": {
                        "type": "integer",
                        "description": "Cuántos minutos antes de la cita avisar. El día antes = 1440. Una hora antes = 60. Media hora = 30.",
                    },
                },
                "required": ["cita_id", "minutos_antes"],
            },
        },
    },
]