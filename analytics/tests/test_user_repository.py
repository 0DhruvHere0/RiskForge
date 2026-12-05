import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from riskforge.db_base import Base
from riskforge.user_repository import UserRepository
@pytest.fixture
def session():
    engine=create_engine(
        "sqlite+pysqlite:///:memory:"
    )
    Base.metadata.create_all(engine)
    with Session(engine) as database_session:
        yield database_session
    Base.metadata.drop_all(engine)
def test_user_repository_creates_and_finds_user(session):
    repository=UserRepository()
    user=repository.create(
        session,
        "  USER@example.com ",
        "Dhruv"
    )
    session.commit()
    assert user.id is not None
    assert user.email=="user@example.com"
    assert repository.get_by_id(
        session,
        user.id
    ).display_name=="Dhruv"
    assert repository.get_by_email(
        session,
        "USER@example.com"
    ).id==user.id
def test_user_repository_returns_none_for_missing_user(session):
    repository=UserRepository()
    assert repository.get_by_id(
        session,
        999
    ) is None
    assert repository.get_by_email(
        session,
        "missing@example.com"
    ) is None