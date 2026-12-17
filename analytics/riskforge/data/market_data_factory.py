from dataclasses import dataclass
from .alpha_vantage_provider import AlphaVantageProvider
from .amfi_provider import AmfiProvider
from .combined_provider import CombinedMarketDataProvider
from .http_client import UrllibJsonClient
from .http_client import UrllibTextClient
from .mfapi_provider import MfapiProvider
from .twelve_data_provider import TwelveDataProvider
from .provider import InstrumentProvider
from .yfinance_provider import YFinanceProvider
@dataclass(frozen=True)
class MarketDataFactoryConfig:
    alphavantage_api_key: str|None=None
    twelve_data_api_key: str|None=None
    twelve_data_base_url: str="https://api.twelvedata.com"
    request_timeout: float=10.0
def create_market_data_provider(
    source: str,
    config: MarketDataFactoryConfig
) -> InstrumentProvider:
    normalized_source=source.strip().lower()
    if normalized_source=="alpha_vantage":
        if not config.alphavantage_api_key:
            raise ValueError(
                "Alpha Vantage API key is required"
            )
        client=UrllibJsonClient(
            "https://www.alphavantage.co",
            timeout=config.request_timeout
        )
        return AlphaVantageProvider(
            api_key=config.alphavantage_api_key,
            client=client
        )
    if normalized_source=="amfi":
        client=UrllibTextClient(
            timeout=config.request_timeout
        )
        return AmfiProvider(
            client=client
        )
    if normalized_source=="combined":
        if config.twelve_data_api_key:
            stock_provider=TwelveDataProvider(
                api_key=config.twelve_data_api_key,
                client=UrllibJsonClient(
                    config.twelve_data_base_url,
                    timeout=config.request_timeout
                )
            )
            stock_source="twelve_data"
            fallback_stock_provider=None
            if config.alphavantage_api_key:
                fallback_stock_provider=AlphaVantageProvider(
                    api_key=config.alphavantage_api_key,
                    client=UrllibJsonClient(
                        "https://www.alphavantage.co",
                        timeout=config.request_timeout
                    )
                )
        elif config.alphavantage_api_key:
            stock_provider=AlphaVantageProvider(
                api_key=config.alphavantage_api_key,
                client=UrllibJsonClient(
                    "https://www.alphavantage.co",
                    timeout=config.request_timeout
                )
            )
            stock_source="alpha_vantage"
            fallback_stock_provider=None
        else:
            raise ValueError(
                "A stock market data API key is required"
            )
        amfi_client=UrllibTextClient(
            timeout=config.request_timeout
        )
        mfapi_client=UrllibJsonClient(
            "https://api.mfapi.in",
            timeout=config.request_timeout
        )
        mutual_fund_provider=AmfiProvider(
            client=amfi_client
        )
        mutual_fund_history_provider=MfapiProvider(
            client=mfapi_client
        )
        yfinance_provider=YFinanceProvider()
        return CombinedMarketDataProvider(
            stock_provider,
            mutual_fund_provider,
            mutual_fund_history_provider,
            stock_source=stock_source,
            fallback_stock_provider=fallback_stock_provider,
            secondary_fallback_stock_provider=yfinance_provider,
            secondary_fallback_stock_source="yfinance"
        )
    raise ValueError(
        f"unsupported market data source: {source}"
    )
