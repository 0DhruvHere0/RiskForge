from pydantic import BaseModel
from .regime_models import RegimeResult
class RegimeResponse(BaseModel):
    symbol: str
    regime: str
    confidence: float
    features: dict[str, float|int]
    drivers: list[str]
    @classmethod
    def from_result(
        cls,
        symbol: str,
        result: RegimeResult
    ):
        return cls(
            symbol=symbol,
            regime=result.regime,
            confidence=result.confidence,
            features=result.features.to_dict(),
            drivers=list(result.drivers)
        )