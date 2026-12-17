from dataclasses import dataclass
import numpy as np
@dataclass(frozen=True)
class HistoricalPriceSeries:
    symbol: str
    dates: list[str]
    closes: np.ndarray
@dataclass(frozen=True)
class InstrumentQuote:
    symbol: str
    provider_symbol: str
    price: float
    currency: str
    exchange: str
    source: str
    as_of: str