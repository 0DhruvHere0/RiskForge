from sqlalchemy import inspect
from riskforge.db_base import Base
from riskforge.db_models import BrokerConnection
from riskforge.db_models import Holding
from riskforge.db_models import Portfolio
from riskforge.db_models import SavedAnalysis
from riskforge.db_models import User
from riskforge.db_models import UserPreference
def test_all_database_tables_are_registered():
    assert set(Base.metadata.tables)=={
        "users",
        "portfolios",
        "holdings",
        "user_preferences",
        "broker_connections",
        "saved_analyses"
    }
def test_database_tables_have_primary_keys():
    for table in Base.metadata.sorted_tables:
        assert len(table.primary_key.columns)==1
def test_user_email_is_unique():
    column=User.__table__.c.email
    assert column.unique is True
def test_holding_has_portfolio_symbol_constraint():
    constraints={
        constraint.name
        for constraint in Holding.__table__.constraints
    }
    assert "uq_holdings_portfolio_symbol" in constraints
def test_broker_account_has_unique_constraint():
    constraints={
        constraint.name
        for constraint in BrokerConnection.__table__.constraints
    }
    assert "uq_broker_connections_account" in constraints