import os
from dataclasses import dataclass


@dataclass
class Config:
    """Base configuration loaded from environment variables."""

    # Flask
    FLASK_ENV: str = os.getenv("FLASK_ENV", "development")
    DEBUG: bool = FLASK_ENV == "development"

    # CORS / frontend
    FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

    # MongoDB
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "focusflow_ai")

    # JSON fallback
    JSON_DATA_PATH: str = os.getenv(
        "JSON_DATA_PATH",
        os.path.join(os.path.dirname(__file__), "data", "tasks.json"),
    )

    # AI provider
    AI_API_KEY: str | None = os.getenv("AI_API_KEY")
    AI_MODEL_NAME: str = os.getenv("AI_MODEL_NAME", "gpt-4.1-mini")


def get_config() -> Config:
    return Config()

