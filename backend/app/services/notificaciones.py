import json

from pywebpush import WebPushException, webpush

from app.config import settings
from app.models.suscripcion import Suscripcion


def enviar_push(suscripcion: Suscripcion, titulo: str, cuerpo: str, url: str) -> str:
    """Envía una notificación al móvil. Devuelve 'enviada', 'caducada' o 'error'."""
    contenido = {
        "notification": {
            "title": titulo,
            "body": cuerpo,
            "icon": "/icons/icon-192x192.png",
            "data": {
                "onActionClick": {
                    "default": {"operation": "navigateLastFocusedOrOpen", "url": url},
                },
            },
        },
    }

    try:
        webpush(
            subscription_info={
                "endpoint": suscripcion.endpoint,
                "keys": {"p256dh": suscripcion.p256dh, "auth": suscripcion.auth},
            },
            data=json.dumps(contenido),
            vapid_private_key=settings.vapid_private_key,
            vapid_claims={"sub": settings.vapid_email},
        )
        return "enviada"
    except WebPushException as error:
        if error.response is not None and error.response.status_code in (404, 410):
            return "caducada"
        return "error"