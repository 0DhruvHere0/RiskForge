from dataclasses import asdict
from dataclasses import dataclass
import numpy as np
from .regime_service import MarketRegimeService
from .regime_models import RegimeLabel
@dataclass(frozen=True)
class RegimeBacktestObservation:
    end_index: int
    regime: RegimeLabel
    confidence: float
@dataclass(frozen=True)
class RegimeBacktestReport:
    observations: tuple[RegimeBacktestObservation, ...]
    regime_counts: dict[str, int]
    transition_count: int
    average_confidence: float
    def __post_init__(self):
        if not self.observations:
            raise ValueError(
                "backtest must contain at least one observation"
            )
        if not 0.0<=self.average_confidence<=1.0:
            raise ValueError(
                "average_confidence must be between 0 and 1"
            )
        if self.transition_count<0:
            raise ValueError(
                "transition_count must be non-negative"
            )
    def to_dict(self)->dict:
        return {
            "observations": [
                asdict(observation)
                for observation in self.observations
            ],
            "regime_counts": dict(self.regime_counts),
            "transition_count": self.transition_count,
            "average_confidence": self.average_confidence
        }
def backtest_regime_service(
    closing_prices: np.ndarray,
    service: MarketRegimeService|None=None,
    minimum_history: int=60,
    step: int=1
)->RegimeBacktestReport:
    prices=np.asarray(
        closing_prices,
        dtype=float
    )
    if prices.ndim!=1:
        raise ValueError(
            "closing_prices must be one-dimensional"
        )
    if prices.size<2:
        raise ValueError(
            "at least two closing prices are required"
        )
    if not np.all(np.isfinite(prices)):
        raise ValueError(
            "closing_prices must contain finite values"
        )
    if np.any(prices<=0.0):
        raise ValueError(
            "closing_prices must be positive"
        )
    if minimum_history<2:
        raise ValueError(
            "minimum_history must be at least 2"
        )
    if prices.size<minimum_history:
        raise ValueError(
            "closing_prices must contain at least minimum_history values"
        )
    if step<1:
        raise ValueError(
            "step must be at least 1"
        )
    selected_service=service or MarketRegimeService(
        window=minimum_history
    )
    observations=[]
    for end_index in range(
        minimum_history,
        prices.size+1,
        step
    ):
        result=selected_service.analyze(
            prices[:end_index]
        )
        observations.append(
            RegimeBacktestObservation(
                end_index=end_index,
                regime=result.regime,
                confidence=result.confidence
            )
        )
    if not observations:
        raise ValueError(
            "backtest produced no observations"
        )
    regime_counts={
        "calm": 0,
        "normal": 0,
        "stressed": 0
    }
    for observation in observations:
        regime_counts[observation.regime]+=1
    transition_count=sum(
        previous.regime!=current.regime
        for previous,current in zip(
            observations,
            observations[1:]
        )
    )
    average_confidence=float(
        np.mean(
            [
                observation.confidence
                for observation in observations
            ]
        )
    )
    return RegimeBacktestReport(
        observations=tuple(observations),
        regime_counts=regime_counts,
        transition_count=transition_count,
        average_confidence=average_confidence
    )