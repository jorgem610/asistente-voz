from dataclasses import dataclass, field


@dataclass
class AccionPendiente:
    """Una tool que el LLM quiere usar y que espera el 'sí' del usuario."""
    tool_call_id: str
    nombre: str
    argumentos: str


@dataclass
class Sesion:
    """La conversación de un usuario."""
    historial: list[dict] = field(default_factory=list)
    pendiente: AccionPendiente | None = None