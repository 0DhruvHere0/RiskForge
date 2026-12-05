import numpy as np
import pytest
from riskforge.regime_features import extract_regime_features
def test_extract_regime_features():
    prices=np.asarray(
        [100.0, 101.0, 99.0, 102.0]
    )
    result=extract_regime_features(
        prices,
        periods_per_year=252.0
    )
    assert result.observation_count==4
    assert result.annualized_volatility>0.0
    assert result.maximum_drawdown<0.0
    assert result.momentum==pytest.approx(
        0.02
    )
def test_extract_regime_features_has_no_drawdown_for_rising_prices():
    result=extract_regime_features(
        np.asarray(
            [100.0, 101.0, 102.0, 103.0]
        )
    )
    assert result.maximum_drawdown==pytest.approx(
        0.0
    )
    assert result.momentum==pytest.approx(
        0.03
    )
def test_extract_regime_features_handles_two_prices():
    result=extract_regime_features(
        np.asarray(
            [100.0, 101.0]
        )
    )
    assert np.isfinite(
        result.annualized_volatility
    )
    assert result.annualized_volatility==0.0
def test_extract_regime_features_rejects_invalid_prices():
    with pytest.raises(ValueError):
        extract_regime_features(
            np.asarray([100.0])
        )
    with pytest.raises(ValueError):
        extract_regime_features(
            np.asarray([100.0, 0.0])
        )
    with pytest.raises(ValueError):
        extract_regime_features(
            np.asarray(
                [[100.0, 101.0]]
            )
        )
def test_extract_regime_features_rejects_non_finite_prices():
    with pytest.raises(ValueError):
        extract_regime_features(
            np.asarray([100.0, np.nan, 102.0])
        )
def test_extract_regime_features_rejects_invalid_periods():
    with pytest.raises(ValueError):
        extract_regime_features(
            np.asarray([100.0, 101.0]),
            periods_per_year=0.0
        )
    with pytest.raises(ValueError):
        extract_regime_features(
            np.asarray([100.0, 101.0]),
            periods_per_year=np.inf
        )