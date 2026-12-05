import numpy as np
from .regime_features import extract_regime_features
from .regime_learning import LearnedRegimeModel
from .regime_model import MarketRegimeClassifier
from .regime_models import RegimeResult
from .regime_windows import build_regime_feature_windows
class MarketRegimeService:
    def __init__(
        self,
        classifier: MarketRegimeClassifier|None=None,
        learned_model: LearnedRegimeModel|None=None,
        periods_per_year: float=252.0,
        window: int=60
    ):
        if not np.isfinite(periods_per_year):
            raise ValueError(
                "periods_per_year must be finite"
            )
        if periods_per_year<=0.0:
            raise ValueError(
                "periods_per_year must be positive"
            )
        if window<2:
            raise ValueError(
                "window must be at least 2"
            )
        self._classifier=classifier or MarketRegimeClassifier()
        self._learned_model=learned_model or LearnedRegimeModel()
        self._periods_per_year=periods_per_year
        self._window=window
    def analyze(
        self,
        closing_prices: np.ndarray
    )->RegimeResult:
        prices=np.asarray(
            closing_prices,
            dtype=float
        )
        features=extract_regime_features(
            prices,
            self._periods_per_year
        )
        if prices.size<self._window:
            return self._classifier.classify(
                features
            )
        windows=build_regime_feature_windows(
            prices,
            self._window,
            self._periods_per_year
        )
        if len(windows)<3:
            return self._classifier.classify(
                features
            )
        self._learned_model.fit(
            windows
        )
        return self._learned_model.predict(
            windows[-1]
        )