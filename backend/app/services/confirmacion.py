import unicodedata

# Tools que necesitan un "sí" antes de ejecutarse
NECESITAN_CONFIRMACION = {"apuntar_cita", "cancelar_cita"}

PALABRAS_SI = {"si", "vale", "claro", "venga", "adelante", "hazlo", "perfecto", "correcto", "ok", "okey"}
FRASES_SI = ("de acuerdo", "por supuesto", "eso es")


def es_afirmativa(texto: str) -> bool:
    """Devuelve True si el usuario ha dicho que sí."""
    # Quitamos tildes: "Sí" -> "si"
    limpio = unicodedata.normalize("NFD", texto.lower())
    limpio = "".join(c for c in limpio if unicodedata.category(c) != "Mn")

    # Quitamos signos: "¡Sí, vale!" -> " si  vale "
    limpio = "".join(c if c.isalnum() or c.isspace() else " " for c in limpio)
    palabras = limpio.split()

    if "no" in palabras:
        return False

    return any(p in PALABRAS_SI for p in palabras) or any(f in limpio for f in FRASES_SI)