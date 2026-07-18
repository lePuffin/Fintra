from sqlalchemy import Engine
from sqlalchemy import create_engine as sqlalchemy_create_engine
from sqlalchemy.orm import Session, sessionmaker

from fintra_backend.db.config import get_database_url


def create_engine(database_url: str | None = None) -> Engine:
    return sqlalchemy_create_engine(database_url or get_database_url(), future=True)


def create_session_factory(database_url: str | None = None) -> sessionmaker[Session]:
    engine = create_engine(database_url)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)