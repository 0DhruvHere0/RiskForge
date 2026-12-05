from riskforge.db_models import BrokerConnection
from riskforge.db_models import Holding
from riskforge.db_models import Portfolio
from riskforge.db_models import SavedAnalysis
from riskforge.db_models import User
from riskforge.db_models import UserPreference
def test_user_relationships_are_configured():
    assert User.portfolios.property.back_populates=="user"
    assert User.preferences.property.back_populates=="user"
    assert User.broker_connections.property.back_populates=="user"
    assert User.saved_analyses.property.back_populates=="user"
def test_portfolio_relationships_are_configured():
    assert Portfolio.user.property.back_populates=="portfolios"
    assert Portfolio.holdings.property.back_populates=="portfolio"
    assert Portfolio.saved_analyses.property.back_populates=="portfolio"
def test_holding_relationship_is_configured():
    assert Holding.portfolio.property.back_populates=="holdings"
def test_analysis_relationships_are_configured():
    assert SavedAnalysis.user.property.back_populates=="saved_analyses"
    assert SavedAnalysis.portfolio.property.back_populates=="saved_analyses"
def test_broker_relationship_is_configured():
    assert BrokerConnection.user.property.back_populates=="broker_connections"
def test_preference_relationship_is_configured():
    assert UserPreference.user.property.back_populates=="preferences"