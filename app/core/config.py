from pathlib import Path
import os


class Settings:
    PROJECT_NAME = "WankaPets Huancayo API"
    VERSION = "1.0.0"
    API_PREFIX = "/api"
    SECRET_KEY = os.getenv("WANKAPETS_SECRET_KEY", "wankapets-huancayo-clave-desarrollo-2024")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60
    REMEMBER_TOKEN_EXPIRE_MINUTES = 60 * 24 * 30
    BASE_URL = os.getenv("WANKAPETS_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
    UPLOAD_DIR = Path(os.getenv("WANKAPETS_UPLOAD_DIR", Path(__file__).resolve().parents[2] / "uploads"))
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "WANKAPETS_CORS_ORIGINS",
            "http://localhost:4200,http://127.0.0.1:4200",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
