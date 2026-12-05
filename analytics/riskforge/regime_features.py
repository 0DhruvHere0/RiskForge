import numpy as np
from .regime_models import RegimeFeatures
def extract_regime_features(
    closing_prices: np.ndarray,
    periods_per_year: float=252.0
)->RegimeFeatures:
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
    if not np.isfinite(periods_per_year):
        raise ValueError(
            "periods_per_year must be finite"
        )
    if periods_per_year<=0.0:
        raise ValueError(
            "periods_per_year must be positive"
        )
    log_returns=np.diff(
        np.log(prices)
    )
    annualized_return=float(
        np.expm1(
            np.mean(log_returns)*periods_per_year
        )
    )
    annualized_volatility=float(
        np.std(
            log_returns,
            ddof=1
        )*np.sqrt(periods_per_year)
        if log_returns.size>1
        else 0.0
    )
    running_max=np.maximum.accumulate(prices)
    drawdowns=prices/running_max-1.0
    maximum_drawdown=float(
        np.min(drawdowns)
    )
    momentum=float(
        prices[-1]/prices[0]-1.0
    )
    return RegimeFeatures(
        annualized_return=annualized_return,
        annualized_volatility=annualized_volatility,
        maximum_drawdown=maximum_drawdown,
        momentum=momentum,
        observation_count=int(prices.size)
    )