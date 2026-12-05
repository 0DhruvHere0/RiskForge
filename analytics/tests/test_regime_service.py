import numpy as np
from riskforge.regime_service import MarketRegimeService
import pytest
def test_short_history_uses_deterministic_classifier():
    service=MarketRegimeService(
        window=60
    )
    result=service.analyze(
        np.asarray(
            [100.0, 101.0, 102.0, 103.0]
        )
    )
    assert result.regime=="calm"
    assert result.drivers
def test_long_history_uses_learned_model():
    prices=np.asarray(
        [
            100.0,
            101.0,
            99.0,
            102.0,
            98.0,
            103.0,
            97.0,
            104.0,
            96.0,
            105.0,
            95.0,
            106.0
        ]*6,
        dtype=float
    )
    service=MarketRegimeService(
        window=10
    )
    result=service.analyze(
        prices
    )
    assert result.regime in {
        "calm",
        "normal",
        "stressed"
    }
    assert 0.50<=result.confidence<=0.99
    assert result.drivers
def test_service_rejects_invalid_configuration():
    with pytest.raises(ValueError):
        MarketRegimeService(
            periods_per_year=0.0
        )
    with pytest.raises(ValueError):
        MarketRegimeService(
            window=1
        )