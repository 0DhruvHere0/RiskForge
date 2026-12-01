import numpy as np
from riskforge.regime_features import extract_regime_features
from riskforge.regime_model import MarketRegimeClassifier
from riskforge.regime_models import RegimeFeatures
def test_classifier_detects_calm_regime():
    features=extract_regime_features(
        np.asarray(
            [100.0, 101.0, 102.0, 103.0, 104.0]
        )
    )
    result=MarketRegimeClassifier().classify(
        features
    )
    assert result.regime=="calm"
    assert result.confidence>=0.60
    assert result.drivers
def test_classifier_detects_stressed_regime():
    features=extract_regime_features(
        np.asarray(
            [100.0, 130.0, 90.0, 70.0, 60.0]
        )
    )
    result=MarketRegimeClassifier().classify(
        features
    )
    assert result.regime=="stressed"
    assert result.confidence>=0.60
    assert "significant portfolio drawdown" in result.drivers
def test_classifier_detects_normal_regime():
    features=RegimeFeatures(
        annualized_return=0.02,
        annualized_volatility=0.24,
        maximum_drawdown=-0.15,
        momentum=-0.04,
        observation_count=100
    )
    result=MarketRegimeClassifier().classify(
        features
    )
    assert result.regime=="normal"
    assert result.drivers
def test_service_returns_serializable_result():
    from riskforge.regime_service import MarketRegimeService
    result=MarketRegimeService().analyze(
        np.asarray(
            [100.0, 101.0, 102.0, 103.0]
        )
    )
    payload=result.to_dict()
    assert payload["regime"] in {
        "calm",
        "normal",
        "stressed"
    }
    assert 0.0<=payload["confidence"]<=1.0