from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from sqlalchemy.orm import Session, sessionmaker

from fintra_backend.db.base import Base
from fintra_backend.db.session import create_engine, create_session_factory


def build_test_app(database_name: str) -> tuple[FastAPI, sessionmaker[Session]]:
    """Build an isolated FastAPI app backed by a fresh file-based SQLite database.

    Shared across service and integration tests so composition stays consistent.
    """

    from fintra_backend.api import create_application_state, create_router

    database_path = Path(".pytest-cache") / database_name
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists():
        database_path.unlink()
    database_url = f"sqlite:///{database_path}"

    session_factory = create_session_factory(database_url)
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    state = create_application_state(database_url)

    app = FastAPI()
    app.include_router(create_router(state))
    return app, session_factory
