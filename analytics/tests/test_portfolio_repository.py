from decimal import Decimal
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from riskforge.db_base import Base
from riskforge.portfolio_repository import PortfolioRepository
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
def test_portfolio_repository_manages_portfolios_and_holdings(
    session
):
    user=UserRepository().create(
        session,
        "owner@example.com"
    )
    repository=PortfolioRepository()
    portfolio=repository.create(
        session,
        user.id,
        "Long Term",
        "inr"
    )
    repository.add_holding(
        session,
        portfolio,
        " ibm ",
        " Equity ",
        Decimal("10"),
        Decimal("230.50"),
        " usd "
    )
    session.commit()
    portfolios=repository.list_for_user(
        session,
        user.id
    )
    holdings=repository.list_holdings(
        session,
        portfolio.id
    )
    assert len(portfolios)==1
    assert portfolios[0].base_currency=="INR"
    assert len(holdings)==1
    assert holdings[0].symbol=="IBM"
    assert holdings[0].instrument_type=="equity"
    assert holdings[0].currency=="USD"
    assert holdings[0].quantity==Decimal("10.00000000")
def test_portfolio_is_scoped_to_owner(session):
    users=UserRepository()
    owner=users.create(
        session,
        "owner@example.com"
    )
    other=users.create(
        session,
        "other@example.com"
    )
    repository=PortfolioRepository()
    portfolio=repository.create(
        session,
        owner.id,
        "Private Portfolio"
    )
    session.commit()
    assert repository.get_for_user(
        session,
        portfolio.id,
        owner.id
    ) is not None
    assert repository.get_for_user(
        session,
        portfolio.id,
        other.id
    ) is None