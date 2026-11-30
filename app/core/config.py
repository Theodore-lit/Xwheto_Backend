"""Configuration centralisée via Pydantic Settings v2."""
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Chemin absolu vers le dossier racine du backend (où se trouve .env)
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Variables d'environnement et configuration de l'application."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE if ENV_FILE.exists() else None,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Projet
    PROJECT_NAME: str = "Xweto Backend API"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: Literal["development", "production", "test"] = "development"

    # Sécurité
    SECRET_KEY: str = Field(
        default="development-insecure-secret-key-replace-in-production",
        description="Clé secrète pour JWT (env var SECRET_KEY)",
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS & Réseau
    CORS_ORIGINS: list[str] = [
        "http://localhost:8081",
        "http://localhost:19006",
        "http://localhost:3000",
        "http://127.0.0.1:8081",
        "http://127.0.0.1:19006",
        "http://127.0.0.1:3000",
        "*",  # Permet le développement mobile via Expo Go
    ]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list[str] = ["*"]
    CORS_ALLOW_HEADERS: list[str] = ["*"]

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_DEFAULT_PER_MINUTE: int = 120
    RATE_LIMIT_AUTH_PER_MINUTE: int = 15

    # Base de données PostgreSQL (async)
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:@localhost:5432/xweto_db",
        description="Connexion async PostgreSQL (asyncpg driver)",
    )
    DATABASE_ECHO: bool = False  # Log les requêtes SQL en debug

    # Paiements
    FEDAPAY_API_KEY: str = Field(default="", description="Clé API Fedapay")
    FEDAPAY_ENV: Literal["development", "production"] = "development"

    # OCR / IA
    OCR_PROVIDER_API_KEY: str = Field(default="", description="Clé API pour OCR (ex: Google Vision)")

    # Notifications multicanal
    SMS_PROVIDER_API_KEY: str = Field(default="", description="Clé API SMS (ex: Twilio)")
    EMAIL_PROVIDER_API_KEY: str = Field(default="", description="Clé API Email (ex: SendGrid)")


# Instance unique (singleton)
settings = Settings()
