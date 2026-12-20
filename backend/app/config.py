from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración del proyecto. Lee los valores del archivo .env."""

    # Claves
    groq_api_key: str

    # Voz a texto
    modelo_stt: str = "whisper-large-v3-turbo"
    idioma: str = "es"
    zona_horaria: str = "Europe/Madrid"

    # LLM
    modelo_llm: str = "openai/gpt-oss-20b"
    max_vueltas: int = 5

    # Texto a voz
    voz_tts: str = "es-ES-ElviraNeural"
    velocidad_tts: str = "-10%"

    # Frontend permitido (CORS)
    cors_origenes: list[str] = ["http://localhost:4200"]

    # Base de datos
    database_url: str

    # Notificaciones push
    vapid_private_key: str
    vapid_public_key: str
    vapid_email: str

    cron_token: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()