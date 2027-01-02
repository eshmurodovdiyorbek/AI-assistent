from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "Diyorbek_AI"
    APP_ENV : str = "development"
    GROQ_API_TOKEN : str
    TAVILY_API_KEY: str
    DEBUG : bool = True
    INTEGRATION_ENCRYPTION_KEY: str
    META_API_VERSION: str = "v27.0"
    GOOGLE_CLIENT_ID: str | None = None
    GOOGLE_CLIENT_SECRET: str | None = None
    GOOGLE_REDIRECT_URI: str = (
        "http://localhost:8000/api/v1/integrations/gmail/callback"
    )

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "Diyorbek_AI_Assistant_db"
    DB_USER: str = "postgres"
    DB_PASSWORD: str


    JWT_SECRET_KEY : str
    JWT_ALGORITHM : str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str
    SMTP_PASSWORD: str
    SMTP_FROM_EMAIL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
print("SETTINGS TYPE:", type(settings))
print("TAVILY KEY EXISTS:", bool(settings.TAVILY_API_KEY))