import numpy as np
import pytest
from riskforge.regime_features import extract_regime_features
from riskforge.regime_learning import LearnedRegimeModel
def test_learned_regime_model_predicts_after_fit():
    calm=extract_regime_features(
        np.asarray(
            [100.0, 101.0, 102.0, 103.0, 104.0]
        )
    )
    normal=extract_regime_features(
        np.asarray(
            [100.0, 105.0, 99.0, 103.0, 101.0]
        )
    )
    stressed=extract_regime_features(
        np.asarray(
            [100.0, 130.0, 90.0, 70.0, 60.0]
        )
    )
    model=LearnedRegimeModel().fit(
        [calm, normal, stressed]
    )
    result=model.predict(
        stressed
    )
    assert result.regime=="stressed"
    assert 0.50<=result.confidence<=0.99
    assert result.drivers
def test_learned_regime_model_requires_fit():
    features=extract_regime_features(
        np.asarray(
            [100.0, 101.0, 102.0]
        )
    )
    with pytest.raises(RuntimeError):
        LearnedRegimeModel().predict(
            features
        )