import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from riskforge.auth_service import AuthService
from riskforge.config import AuthConfig
from riskforge.db_base import Base
def auth_config():
    return AuthConfig(
        jwt_secret="test-secret-with-at-least-32-characters",
        access_token_minutes=60,
        jwt_algorithm="HS256"
    )
@pytest.fixture
def session():
    engine=create_engine(
        "sqlite+pysqlite:///:memory:"
    )
    Base.metadata.create_all(engine)
    with Session(engine) as database_session:
        yield database_session
    Base.metadata.drop_all(engine)
def test_register_creates_user_and_token(session):
    result=AuthService(
        auth_config=auth_config()
    ).register(
        session,
        "USER@example.com",
        "correct horse battery staple",
        "Dhruv"
    )
    session.commit()
    assert result.user.email=="user@example.com"
    assert result.user.password_hash is not None
    assert result.access_token
    assert result.expires_in==3600
def test_login_returns_token_for_valid_credentials(session):
    service=AuthService(
        auth_config=auth_config()
    )
    service.register(
        session,
        "user@example.com",
        "correct horse battery staple"
    )
    result=service.login(
        session,
        "USER@example.com",
        "correct horse battery staple"
    )
    assert result.user.email=="user@example.com"
    assert result.access_token
def test_login_rejects_invalid_credentials(session):
    service=AuthService(
        auth_config=auth_config()
    )
    service.register(
        session,
        "user@example.com",
        "correct horse battery staple"
    )
    with pytest.raises(ValueError):
        service.login(
            session,
            "user@example.com",
            "wrong password"
        )
def test_register_rejects_duplicate_email(session):
    service=AuthService(
        auth_config=auth_config()
    )
    service.register(
        session,
        "user@example.com",
        "correct horse battery staple"
    )
    with pytest.raises(ValueError):
        service.register(
            session,
            "USER@example.com",
            "another valid password"
        )