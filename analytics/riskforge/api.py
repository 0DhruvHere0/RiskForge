import os
import random
from datetime import date
import numpy as np
from fastapi import Depends
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic import Field
from pydantic import model_validator
from .api_errors import runtime_error_handler
from .api_errors import value_error_handler
from .data.portfolio_data import PortfolioDataService
from .data.portfolio_data import PortfolioHolding
from .observability import RequestIdMiddleware
from .observability import configure_logging
from .portfolio_forecast import ForecastHolding
from .portfolio_service import PortfolioAnalysisService
from .regime_analysis import RegimeAnalysisService
from .regime_api import create_regime_router
from .security import allowed_origins
from .security import require_api_key
from .auth_api import create_auth_router
from .database import create_default_session_factory
from .portfolio_api import create_portfolio_router
from .quote_schemas import InstrumentQuoteResponse
class HoldingRequest(BaseModel):
    symbol: str
    quantity: float=Field(gt=0.0)
    purchase_price: float=Field(gt=0.0)
    current_price: float=Field(gt=0.0)
    drift: float
    volatility: float=Field(gt=0.0)
class PortfolioForecastRequest(BaseModel):
    holdings: list[HoldingRequest]=Field(min_length=1)
    start: date
    end: date
    horizon: float=Field(gt=0.0)
    path_count: int=Field(gt=0)
    seed: int
    @model_validator(mode="after")
    def validate_dates(self):
        if self.start>self.end:
            raise ValueError(
                "start must not be after end"
            )
        return self
class PortfolioForecastResponse(BaseModel):
    expected_value: float
    lower_value: float
    median_value: float
    upper_value: float
    sample_paths: list[list[float]]
    historical_dates: list[str]
    historical_values: list[float]
def historical_portfolio_values(result, holdings, quantities):
    values=np.zeros(
        len(result.dataset.dates),
        dtype=float
    )
    for index, holding in enumerate(holdings):
        values+=result.dataset.closing_prices[:,index]*quantities[holding.symbol]
    return values.tolist()
def sample_forecast_paths(result, holdings, quantities, seed):
    historical_values=historical_portfolio_values(
        result,
        holdings,
        quantities
    )
    initial_value=historical_values[-1]
    terminal_values=result.summary.values
    sample_count=min(48, len(terminal_values))
    point_count=36
    paths=[]
    for path_index, terminal_value in enumerate(
        terminal_values[:sample_count]
    ):
        generator=random.Random(seed+path_index)
        walk=[]
        current_walk=0.0
        for _ in range(point_count):
            current_walk+=generator.gauss(0.0, 1.0)
            walk.append(current_walk)
        final_walk=walk[-1]
        amplitude=max(
            abs(float(terminal_value)-initial_value)*0.12,
            abs(initial_value)*0.015
        )
        path=[]
        for index in range(point_count):
            progress=index/(point_count-1)
            bridge=walk[index]-progress*final_walk
            path.append(
                max(
                    0.0,
                    float(
                        initial_value+
                        (float(terminal_value)-initial_value)*progress+
                        bridge*amplitude
                    )
                )
            )
        paths.append(path)
    return paths
def create_app(
    data_service: PortfolioDataService,
    analysis_service: PortfolioAnalysisService,
    regime_analysis_service=None,
    session_factory=None
):
    production=os.getenv(
        "RISKFORGE_ENV",
        "development"
    ).lower()=="production"
    app=FastAPI(
        title="RiskForge Analytics",
        version="0.1.0",
        docs_url=None if production else "/docs",
        redoc_url=None if production else "/redoc",
        openapi_url=None if production else "/openapi.json"
    )
    selected_session_factory=(
        session_factory
        or create_default_session_factory()
    )
    app.include_router(
        create_auth_router(
            selected_session_factory
        )
    )
    app.include_router(
        create_portfolio_router(
            selected_session_factory
        )
    )
    configure_logging()
    app.add_middleware(
        RequestIdMiddleware
    )
    app.add_exception_handler(
        ValueError,
        value_error_handler
    )
    app.add_exception_handler(
        RuntimeError,
        runtime_error_handler
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins(),
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["*"]
    )
    @app.get("/health")
    def health():
        return {"status": "ok"}
    @app.get(
        "/instruments/search",
        dependencies=[Depends(require_api_key)]
    )
    def search_instruments(query: str):
        instruments=data_service.search(
            query
        )
        return [
            {
                "symbol": instrument.symbol,
                "name": instrument.name,
                "instrument_type": instrument.instrument_type.lower().replace(
                    " ",
                    "_"
                ),
                "exchange": instrument.exchange,
                "currency": instrument.currency,
                "source": data_service.source_for(
                    instrument.symbol
                )
            }
            for instrument in instruments
        ]
    @app.get(
        "/instruments/{symbol}/quote",
        response_model=InstrumentQuoteResponse,
        dependencies=[Depends(require_api_key)]
    )
    def instrument_quote(symbol: str):
        quote=data_service.load_quote(symbol)
        return InstrumentQuoteResponse(
            symbol=quote.symbol,
            provider_symbol=quote.provider_symbol,
            price=quote.price,
            currency=quote.currency,
            exchange=quote.exchange,
            source=quote.source,
            as_of=quote.as_of
        )
    @app.post(
        "/portfolio/forecast",
        response_model=PortfolioForecastResponse,
        dependencies=[Depends(require_api_key)]
    )
    def portfolio_forecast(
        request: PortfolioForecastRequest
    ):
        holdings=[
            PortfolioHolding(
                symbol=item.symbol,
                quantity=item.quantity,
                purchase_price=item.purchase_price
            )
            for item in request.holdings
        ]
        forecast_holdings=[
            ForecastHolding(
                symbol=item.symbol,
                current_price=item.current_price,
                drift=item.drift,
                volatility=item.volatility
            )
            for item in request.holdings
        ]
        quantities={
            item.symbol: item.quantity
            for item in request.holdings
        }
        result=analysis_service.analyze(
            holdings,
            forecast_holdings,
            quantities,
            request.start,
            request.end,
            request.horizon,
            request.path_count,
            request.seed
        )
        return PortfolioForecastResponse(
            expected_value=result.summary.expected_value,
            lower_value=result.summary.lower_value,
            median_value=result.summary.median_value,
            upper_value=result.summary.upper_value,
            sample_paths=sample_forecast_paths(
                result,
                forecast_holdings,
                quantities,
                request.seed
            ),
            historical_dates=result.dataset.dates,
            historical_values=historical_portfolio_values(
                result,
                forecast_holdings,
                quantities
            )
        )
    @app.get(
        "/instruments/{symbol}/forecast",
        response_model=PortfolioForecastResponse,
        dependencies=[Depends(require_api_key)]
    )
    def instrument_forecast(
        symbol: str,
        start: date,
        end: date,
        horizon: float=10.0,
        path_count: int=1000,
        seed: int=42
    ):
        instruments=data_service.search(symbol)
        instrument=next(
            (
                item
                for item in instruments
                if item.symbol.upper()==symbol.upper()
            ),
            None
        )
        if instrument is None:
            raise ValueError(
                f"instrument not found: {symbol}"
            )
        history=data_service.load_history(
            [PortfolioHolding(symbol, 1.0, 1.0)],
            start,
            end
        )[symbol]
        current_price=float(history.closes[-1])
        holding=PortfolioHolding(
            symbol,
            1.0,
            current_price
        )
        forecast_holding=ForecastHolding(
            symbol,
            current_price,
            0.05,
            0.20
        )
        result=analysis_service.analyze(
            [holding],
            [forecast_holding],
            {symbol: 1.0},
            start,
            end,
            horizon,
            path_count,
            seed
        )
        return PortfolioForecastResponse(
            expected_value=result.summary.expected_value,
            lower_value=result.summary.lower_value,
            median_value=result.summary.median_value,
            upper_value=result.summary.upper_value,
            sample_paths=sample_forecast_paths(
                result,
                [forecast_holding],
                {symbol: 1.0},
                seed
            ),
            historical_dates=result.dataset.dates,
            historical_values=historical_portfolio_values(
                result,
                [forecast_holding],
                {symbol: 1.0}
            )
        )
    if regime_analysis_service is not None:
        app.include_router(
            create_regime_router(
                regime_analysis_service
            )
        )
    return app
