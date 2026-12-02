from .api import create_app
from .data.configured_provider import ConfiguredMarketDataProvider
from .data.cached_provider import CachedInstrumentProvider
from .data.portfolio_data import PortfolioDataService
from .portfolio_forecast import PortfolioForecaster
from .portfolio_service import PortfolioAnalysisService
from .regime_analysis import RegimeAnalysisService
from .regime_service import MarketRegimeService
def create_application(provider=None):
    selected_provider=CachedInstrumentProvider(
        provider or ConfiguredMarketDataProvider()
    )
    data_service=PortfolioDataService(
        selected_provider
    )
    analysis_service=PortfolioAnalysisService(
        data_service,
        PortfolioForecaster()
    )
    regime_analysis_service=RegimeAnalysisService(
        selected_provider,
        MarketRegimeService()
    )
    return create_app(
        data_service,
        analysis_service,
        regime_analysis_service
    )