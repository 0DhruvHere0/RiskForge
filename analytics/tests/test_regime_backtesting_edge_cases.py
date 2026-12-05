import numpy as np
import pytest
from riskforge.regime_backtesting import backtest_regime_service
def test_backtest_rejects_insufficient_history():
    with pytest.raises(ValueError):
        backtest_regime_service(
            np.asarray([100.0, 101.0]),
            minimum_history=3
        )
def test_backtest_rejects_invalid_prices():
    with pytest.raises(ValueError):
        backtest_regime_service(
            np.asarray([100.0, np.nan, 102.0]),
            minimum_history=2
        )
    with pytest.raises(ValueError):
        backtest_regime_service(
            np.asarray([100.0, 0.0, 102.0]),
            minimum_history=2
        )
def test_backtest_rejects_invalid_configuration():
    prices=np.asarray(
        [100.0, 101.0, 102.0]
    )
    with pytest.raises(ValueError):
        backtest_regime_service(
            prices,
            minimum_history=1
        )
    with pytest.raises(ValueError):
        backtest_regime_service(
            prices,
            minimum_history=2,
            step=0
        )