from datetime import date
from .provider import InstrumentProvider
class CombinedMarketDataProvider:
    def __init__(
        self,
        stock_provider: InstrumentProvider,
        mutual_fund_provider: InstrumentProvider,
        mutual_fund_history_provider=None,
        stock_source: str="alpha_vantage",
        fallback_stock_provider=None,
        fallback_stock_source: str="alpha_vantage",
        secondary_fallback_stock_provider=None,
        secondary_fallback_stock_source: str="yfinance"
    ):
        self._stock_provider=stock_provider
        self._mutual_fund_provider=mutual_fund_provider
        self._mutual_fund_history_provider=(
            mutual_fund_history_provider
            or mutual_fund_provider
        )
        self._stock_source=stock_source
        self._fallback_stock_provider=fallback_stock_provider
        self._fallback_stock_source=fallback_stock_source
        self._sources={}
        self._instruments={}
        self._secondary_fallback_stock_provider=(
            secondary_fallback_stock_provider
        )
        self._secondary_fallback_stock_source=(
            secondary_fallback_stock_source
        )
    def search(self, query: str):
        stocks=self._stock_provider.search(query)
        mutual_funds=self._mutual_fund_provider.search(query)
        instruments=[]
        for instrument in stocks:
            self._sources[instrument.symbol]=(
                self._stock_provider,
                self._stock_source
            )
            self._instruments[instrument.symbol]=instrument
            instruments.append(instrument)
        for instrument in mutual_funds:
            self._sources[instrument.symbol]=(
                self._mutual_fund_history_provider,
                "amfi"
            )
            self._instruments[instrument.symbol]=instrument
            instruments.append(instrument)
        return instruments
    def source_for(self, symbol: str):
        source=self._sources.get(symbol)
        if source is None:
            return "unknown"
        return source[1]
    def history(
        self,
        instrument_or_symbol,
        start: date,
        end: date
    ):
        symbol=(
            instrument_or_symbol.symbol
            if hasattr(instrument_or_symbol, "symbol")
            else instrument_or_symbol
        )
        source=self._sources.get(symbol)
        instrument=self._instruments.get(symbol)
        if source is None or instrument is None:
            matches=self.search(symbol)
            instrument=next(
                (
                    item
                    for item in matches
                    if item.symbol==symbol
                ),
                None
            )
            if instrument is None:
                raise ValueError(
                    f"instrument not found: {symbol}"
                )
            source=self._sources[symbol]
        try:
            return source[0].history(
                instrument,
                start,
                end
            )
        except (RuntimeError, ValueError) as primary_error:
            fallback_candidates=[
                (
                    self._fallback_stock_provider,
                    self._fallback_stock_source
                ),
                (
                    self._secondary_fallback_stock_provider,
                    self._secondary_fallback_stock_source
                )
            ]
            for fallback_provider, fallback_source in fallback_candidates:
                if fallback_provider is None:
                    continue
                try:
                    history=fallback_provider.history(
                        instrument,
                        start,
                        end
                    )
                    self._sources[symbol]=(
                        fallback_provider,
                        fallback_source
                    )
                    return history
                except (RuntimeError, ValueError):
                    continue
            raise primary_error