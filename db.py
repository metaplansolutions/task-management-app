"""Database initialization and session management."""

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session

from models import Base


def init_db(url: str) -> Engine:
    """Create the engine and all tables, return the engine."""
    engine = create_engine(url, echo=False)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine: Engine) -> sessionmaker[Session]:
    """Return a sessionmaker bound to the given engine."""
    return sessionmaker(bind=engine, expire_on_commit=False)
