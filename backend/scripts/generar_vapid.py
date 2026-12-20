import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec


def a_base64(datos: bytes) -> str:
    """Convierte bytes a base64 'url-safe' y sin '=' al final (el formato que piden los navegadores)."""
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode()


if __name__ == "__main__":
    clave = ec.generate_private_key(ec.SECP256R1())

    privada = clave.private_numbers().private_value.to_bytes(32, "big")
    publica = clave.public_key().public_bytes(
        serialization.Encoding.X962,
        serialization.PublicFormat.UncompressedPoint,
    )

    print(f"VAPID_PRIVATE_KEY={a_base64(privada)}")
    print(f"VAPID_PUBLIC_KEY={a_base64(publica)}")