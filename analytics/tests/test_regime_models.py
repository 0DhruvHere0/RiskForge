import pytest
from riskforge.regime_models import RegimeFeatures
from riskforge.regime_models import RegimeResult
import numpy as np
def test_regime_features_are_serializable():
    features=RegimeFeatures(
        annualized_return=0.08,
        annualized_volatility=0.16,
        maximum_drawdown=-0.12,
        momentum=0.04,
        observation_count=100
    )
    assert features.to_dict()=={
        "annualized_return": 0.08,
        "annualized_volatility": 0.16,
        "maximum_drawdown": -0.12,
        "momentum": 0.04,
        "observation_count": 100
    }
def test_regime_result_is_serializable():
    features=RegimeFeatures(
        annualized_return=0.08,
        annualized_volatility=0.16,
        maximum_drawdown=-0.12,
        momentum=0.04,
        observation_count=100
    )
    result=RegimeResult(
        regime="normal",
        confidence=0.82,
        features=features,
        drivers=("stable volatility",)
    )
    assert result.to_dict()["regime"]=="normal"
    assert result.to_dict()["confidence"]==0.82
    assert result.to_dict()["drivers"]==[
        "stable volatility"
    ]
def test_invalid_confidence_is_rejected():
    features=RegimeFeatures(
        annualized_return=0.08,
        annualized_volatility=0.16,
        maximum_drawdown=-0.12,
        momentum=0.04,
        observation_count=100
    )
    with pytest.raises(ValueError):
        RegimeResult(
            regime="normal",
            confidence=1.2,
            features=features,
            drivers=("stable volatility",)
        )
def test_regime_features_reject_non_finite_values():
    with pytest.raises(ValueError):
        RegimeFeatures(
            annualized_return=np.nan,
            annualized_volatility=0.2,
            maximum_drawdown=-0.1,
            momentum=0.05,
            observation_count=10
        )
def test_regime_result_rejects_invalid_regime():
    features=RegimeFeatures(
        annualized_return=0.1,
        annualized_volatility=0.2,
        maximum_drawdown=-0.1,
        momentum=0.05,
        observation_count=10
    )
    with pytest.raises(ValueError):
        RegimeResult(
            regime="unknown",
            confidence=0.8,
            features=features,
            drivers=("test driver",)
        )