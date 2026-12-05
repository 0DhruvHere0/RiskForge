from dataclasses import asdict
from dataclasses import dataclass
from typing import Literal
from math import isfinite
RegimeLabel=Literal[
    "calm",
    "normal",
    "stressed"
]
@dataclass(frozen=True)
class RegimeFeatures:
    annualized_return: float
    annualized_volatility: float
    maximum_drawdown: float
    momentum: float
    observation_count: int
    def __post_init__(self):
        if self.observation_count<2:
            raise ValueError(
                "observation_count must be at least 2"
            )
        if not all(
            isfinite(value)
            for value in (
                self.annualized_return,
                self.annualized_volatility,
                self.maximum_drawdown,
                self.momentum
            )
        ):
            raise ValueError(
                "regime features must be finite"
            )
        if self.annualized_volatility<0.0:
            raise ValueError(
                "annualized_volatility must be non-negative"
            )
        if self.maximum_drawdown>0.0:
            raise ValueError(
                "maximum_drawdown must be non-positive"
            )
    def to_dict(
        self
    )->dict[str, float|int]:
        return asdict(self)
@dataclass(frozen=True)
class RegimeResult:
    regime: RegimeLabel
    confidence: float
    features: RegimeFeatures
    drivers: tuple[str, ...]
    def __post_init__(self):
        if self.regime not in {
            "calm",
            "normal",
            "stressed"
        }:
            raise ValueError(
                "invalid regime label"
            )
        if not isfinite(self.confidence):
            raise ValueError(
                "confidence must be finite"
            )
        if not 0.0<=self.confidence<=1.0:
            raise ValueError(
                "confidence must be between 0 and 1"
            )
        if not self.drivers:
            raise ValueError(
                "drivers must not be empty"
            )
    def to_dict(self)->dict:
        return {
            "regime": self.regime,
            "confidence": self.confidence,
            "features": self.features.to_dict(),
            "drivers": list(self.drivers)
        }