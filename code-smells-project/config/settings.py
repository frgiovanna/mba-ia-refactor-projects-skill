import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings:
    DATABASE = os.getenv("DATABASE_PATH", str(PROJECT_ROOT / "loja.db"))
    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "5000"))
