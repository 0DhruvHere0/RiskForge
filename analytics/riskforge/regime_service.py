import numpy as np
from .regime_features import extract_regime_features
from .regime_model import MarketRegimeClassifier
from .regime_models import RegimeResult
class MarketRegimeService:
    def __init__(
        self,
        classifier: MarketRegimeClassifier|None=None,
        periods_per_year: float=252.0
    ):
        self._classifier=classifier or MarketRegimeClassifier()
        self._periods_per_year=periods_per_year
    def analyze(
        self,
        closing_prices: np.ndarray
    )->RegimeResult:
        features=extract_regime_features(
            closing_prices,
            self._periods_per_year
        )
        return self._classifier.classify(
            features
        )