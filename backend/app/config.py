from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Configuración del proyecto. Lee los valores del archivo .env."""

    groq_api_key: str

    modelo_stt: str = "whisper-large-v3-turbo"
    idioma: str = "es"

    modelo_llm: str = "llama-3.3-70b-versatile"
    max_vueltas: int = 5

    voz_tts: str = "es-ES-ElviraNeural"
    velocidad_tts: str = "-10%"

    cors_origenes: list[str] = ["http://localhost:4200"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()