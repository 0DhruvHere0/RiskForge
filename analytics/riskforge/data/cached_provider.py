from datetime import date
from .instruments import Instrument
from .models import HistoricalPriceSeries
class CachedInstrumentProvider:
    def __init__(self, provider):
        self._provider=provider
        self._search_cache={}
        self._history_cache={}
    def search(
        self,
        query: str,
        instrument_type: str|None=None
    ) -> list[Instrument]:
        key=(query.strip().lower(), instrument_type)
        if key not in self._search_cache:
            try:
                self._search_cache[key]=self._provider.search(
                    query,
                    instrument_type
                )
            except TypeError:
                self._search_cache[key]=self._provider.search(
                    query
                )
        return self._search_cache[key]
    def history(
        self,
        instrument,
        start: date|None=None,
        end: date|None=None
    ) -> HistoricalPriceSeries:
        symbol=(
            instrument.symbol
            if hasattr(instrument, "symbol")
            else instrument
        )
        key=(symbol, start, end)
        if key not in self._history_cache:
            resolved=instrument
            if not hasattr(resolved, "symbol"):
                matches=self._provider.search(
                    symbol
                )
                resolved=next(
                    (
                        item
                        for item in matches
                        if item.symbol==symbol
                    ),
                    None
                )
                if resolved is None:
                    raise ValueError(
                        f"instrument not found: {symbol}"
                    )
            self._history_cache[key]=self._provider.history(
                resolved,
                start,
                end
            )
        return self._history_cache[key]
    def source_for(self, symbol: str):
        source_for=getattr(
            self._provider,
            "source_for",
            None
        )
        if source_for is None:
            return "configured_provider"
        return source_for(symbol)