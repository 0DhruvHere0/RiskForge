from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from riskforge.api import create_app
from riskforge.data.portfolio_data import PortfolioDataService
from riskforge.db_base import Base
from sqlalchemy.pool import StaticPool
def test_auth_routes_register_login_and_me():
    engine=create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={
            "check_same_thread": False
        },
        poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session_factory=sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False
    )
    app=create_app(
        PortfolioDataService(None),
        None,
        session_factory=session_factory
    )
    client=TestClient(app)
    registration=client.post(
        "/auth/register",
        json={
            "email": "user@example.com",
            "password": "correct horse battery staple",
            "display_name": "Dhruv"
        }
    )
    assert registration.status_code==201
    token=registration.json()["access_token"]
    login=client.post(
        "/auth/login",
        json={
            "email": "user@example.com",
            "password": "correct horse battery staple"
        }
    )
    assert login.status_code==200
    profile=client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
    assert profile.status_code==200
    assert profile.json()["email"]=="user@example.com"