from datetime import date
import numpy as np
import pandas as pd
from riskforge.data.combined_provider import CombinedMarketDataProvider
from riskforge.data.instruments import Instrument
from riskforge.data.models import HistoricalPriceSeries
from riskforge.data.yfinance_provider import YFinanceProvider
class FakeTicker:
    def history(
        self,
        start=None,
        end=None,
        auto_adjust=False,
        actions=False
    ):
        return pd.DataFrame(
            {
                "Close": [1200.0, 1232.7]
            },
            index=pd.to_datetime(
                [
                    "2026-12-16",
                    "2026-12-17"
                ]
            )
        )
def test_yfinance_maps_nse_symbol_to_ns():
    instrument=Instrument(
        symbol="RELIANCE",
        name="Reliance Industries",
        instrument_type="equity",
        exchange="NSE",
        currency="INR"
    )
    assert YFinanceProvider._ticker(instrument)=="RELIANCE.NS"
def test_yfinance_loads_nse_history(monkeypatch):
    monkeypatch.setattr(
        "riskforge.data.yfinance_provider.yf.Ticker",
        lambda symbol: FakeTicker()
    )
    instrument=Instrument(
        symbol="RELIANCE",
        name="Reliance Industries",
        instrument_type="equity",
        exchange="NSE",
        currency="INR"
    )
    history=YFinanceProvider().history(
        instrument,
        date(2026,12,1),
        date(2026,12,17)
    )
    assert history.symbol=="RELIANCE"
    assert history.dates==[
        "2026-12-16",
        "2026-12-17"
    ]
    assert np.allclose(
        history.closes,
        [1200.0,1232.7]
    )
def test_combined_provider_uses_yfinance_after_primary_failure():
    instrument=Instrument(
        symbol="RELIANCE",
        name="Reliance Industries",
        instrument_type="equity",
        exchange="NSE",
        currency="INR"
    )
    class FailingProvider:
        def search(self, query: str):
            return [instrument]
        def history(self, instrument, start, end):
            raise RuntimeError("primary provider failed")
    class EmptyProvider:
        def search(self, query: str):
            return []
    class FallbackProvider:
        def history(self, instrument, start, end):
            return HistoricalPriceSeries(
                symbol=instrument.symbol,
                dates=["2026-12-17"],
                closes=np.asarray([1232.7])
            )
    provider=CombinedMarketDataProvider(
        stock_provider=FailingProvider(),
        mutual_fund_provider=EmptyProvider(),
        stock_source="twelve_data",
        secondary_fallback_stock_provider=FallbackProvider(),
        secondary_fallback_stock_source="yfinance"
    )
    matches=provider.search("RELIANCE")
    history=provider.history(
        matches[0],
        date(2026,12,1),
        date(2026,12,17)
    )
    assert history.closes.tolist()==[1232.7]
    assert provider.source_for("RELIANCE")=="yfinance"