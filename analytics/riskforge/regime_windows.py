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
    if not np.all(np.isfinite(prices)):
        raise ValueError(
            "closing_prices must contain finite values"
        )
    if np.any(prices<=0.0):
        raise ValueError(
            "closing_prices must be positive"
        )
    if not np.isfinite(periods_per_year):
        raise ValueError(
            "periods_per_year must be finite"
        )
    if periods_per_year<=0.0:
        raise ValueError(
            "periods_per_year must be positive"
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