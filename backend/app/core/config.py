from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # -------------------------
    # Application
    # -------------------------
    APP_NAME: str
    ENVIRONMENT: str
    secret_key: str
    client_id: str
    client_secret: str
    # -------------------------
    # LLM
    # -------------------------
    LLM_PROVIDER: str = "ollama"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:3b"
    MISTRAL_API_KEY: str = ""
    MISTRAL_MODEL: str = ""
    # -------------------------
    # Database
    # -------------------------
    DATABASE_URL: str

    # -------------------------
    # JWT Authentication
    # -------------------------
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int

    # -------------------------
    # Google OAuth
    # -------------------------
    GOOGLE_CLIENT_SECRET_FILE: str = "client_secret.json"

    GOOGLE_REDIRECT_URI: str = (
        "http://localhost:8000/email/google/callback"
    )

    GOOGLE_SCOPES: list[str] = [
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.modify",
        "https://www.googleapis.com/auth/gmail.send",
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()