import os
from pathlib import Path

DEFAULT_DATABASE_PATH = Path(__file__).resolve().parents[3] / "data" / "fintra.db"


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    DEFAULT_DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{DEFAULT_DATABASE_PATH}"