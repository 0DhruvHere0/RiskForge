import numpy as np
import pytest
from riskforge.regime_windows import build_regime_feature_windows
def test_build_regime_feature_windows():
    features=build_regime_feature_windows(
        np.asarray(
            [100.0, 101.0, 102.0, 103.0, 104.0]
        ),
        window=3
    )
    assert len(features)==3
    assert features[0].observation_count==3
    assert features[-1].momentum==pytest.approx(
        104.0/102.0-1.0
    )
def test_build_regime_feature_windows_rejects_short_series():
    with pytest.raises(ValueError):
        build_regime_feature_windows(
            np.asarray(
                [100.0, 101.0]
            ),
            window=3
        )
def test_build_regime_feature_windows_rejects_invalid_prices():
    with pytest.raises(ValueError):
        build_regime_feature_windows(
            np.asarray([100.0, np.nan, 102.0]),
            window=2
        )
    with pytest.raises(ValueError):
        build_regime_feature_windows(
            np.asarray([100.0, 101.0, 102.0]),
            window=2,
            periods_per_year=0.0
        )