import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


def get_db_path() -> Path:
    load_dotenv()
    _db_path = os.getenv("URL_SHORTENER_DB", str(BASE_DIR / "urls.db"))
    _db_path = Path(_db_path)
    if not _db_path.is_absolute():
        _db_path = BASE_DIR / _db_path
    return _db_path.resolve()

ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:8000").split(",")
    if origin.strip()
]
