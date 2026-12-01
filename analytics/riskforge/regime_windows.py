import numpy as np
from .regime_features import extract_regime_features
from .regime_models import RegimeFeatures
def build_regime_feature_windows(
    closing_prices: np.ndarray,
    window: int=60,
    periods_per_year: float=252.0
)->list[RegimeFeatures]:
    prices=np.asarray(
        closing_prices,
        dtype=float
    )
    if window<2:
        raise ValueError(
            "window must be at least 2"
        )
    if prices.ndim!=1:
        raise ValueError(
            "closing_prices must be one-dimensional"
        )
    if prices.size<window:
        raise ValueError(
            "closing_prices must contain at least window values"
        )
    return [
        extract_regime_features(
            prices[index-window:index],
            periods_per_year
        )
        for index in range(
            window,
            prices.size+1
        )
    ]