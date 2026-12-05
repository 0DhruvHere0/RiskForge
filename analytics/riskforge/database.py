from collections.abc import Generator
from sqlalchemy import Engine
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from .config import DatabaseConfig
from .config import load_database_config
def create_database_engine(
    config: DatabaseConfig|None=None
)->Engine:
    selected_config=config or load_database_config()
    return create_engine(
        selected_config.database_url,
        pool_size=selected_config.pool_size,
        max_overflow=selected_config.max_overflow,
        pool_pre_ping=selected_config.pool_pre_ping
    )
def create_session_factory(
    engine: Engine
)->sessionmaker[Session]:
    return sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False
    )
def get_session(
    factory: sessionmaker[Session]
)->Generator[Session, None, None]:
    session=factory()
    try:
        yield session
    finally:
        session.close()
def create_default_session_factory():
    return create_session_factory(
        create_database_engine()
    )