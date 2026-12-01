from datetime import date
from .regime_models import RegimeResult
from .regime_service import MarketRegimeService
class RegimeAnalysisService:
    def __init__(
        self,
        provider,
        regime_service: MarketRegimeService|None=None
    ):
        self._provider=provider
        self._regime_service=regime_service or MarketRegimeService()
    def analyze(
        self,
        symbol: str,
        start: date,
        end: date
    )->tuple[str, RegimeResult]:
        if not symbol.strip():
            raise ValueError(
                "symbol must not be empty"
            )
        if start>end:
            raise ValueError(
                "start must not be after end"
            )
        instruments=self._provider.search(
            symbol
        )
        instrument=next(
            (
                item
                for item in instruments
                if item.symbol.upper()==symbol.upper()
            ),
            None
        )
        if instrument is None:
            raise KeyError(
                f"instrument not found: {symbol}"
            )
        history=self._provider.history(
            instrument,
            start,
            end
        )
        return (
            instrument.symbol,
            self._regime_service.analyze(
                history.closes
            )
        )