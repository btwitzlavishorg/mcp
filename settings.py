from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Root project directory
BASE_DIR = Path(__file__).resolve().parent

class Settings(BaseSettings):
    """Application settings and path definitions."""
    APP_NAME: str = "Smart Research Assistant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Storage paths
    UPLOADS_DIR: Path = BASE_DIR / "uploads"
    DATABASE_DIR: Path = BASE_DIR / "database"
    LOGS_DIR: Path = BASE_DIR / "logs"
    DB_PATH: Path = BASE_DIR / "database" / "research.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

# Ensure runtime directories exist
for folder in [settings.UPLOADS_DIR, settings.DATABASE_DIR, settings.LOGS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)
