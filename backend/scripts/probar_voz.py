import io

import sounddevice as sd
from scipy.io.wavfile import write

from app.services.stt import transcribir_audio

FRECUENCIA = 16000


def grabar_audio(segundos: int = 5) -> bytes:
    """Graba desde el micrófono y devuelve el audio .wav en bytes."""
    print(f"Grabando {segundos} segundos... ¡habla!")
    audio = sd.rec(
        int(segundos * FRECUENCIA),
        samplerate=FRECUENCIA,
        channels=1,
        dtype="int16",
    )
    sd.wait()
    print("Grabación terminada")

    buffer = io.BytesIO()
    write(buffer, FRECUENCIA, audio)
    return buffer.getvalue()


if __name__ == "__main__":
    audio = grabar_audio(segundos=5)
    texto = transcribir_audio(audio, "grabacion.wav")
    print(f"Has dicho: {texto}")