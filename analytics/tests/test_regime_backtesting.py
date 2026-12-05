import numpy as np
from riskforge.regime_backtesting import backtest_regime_service
def test_backtest_produces_rolling_observations():
    prices=np.linspace(
        100.0,
        140.0,
        20
    )
    report=backtest_regime_service(
        prices,
        minimum_history=5
    )
    assert len(report.observations)==16
    assert report.regime_counts["calm"]>=1
    assert 0.0<=report.average_confidence<=1.0
    assert report.transition_count>=0
def test_backtest_serializes_results():
    prices=np.asarray(
        [
            100.0,
            101.0,
            99.0,
            102.0,
            98.0,
            103.0,
            97.0,
            104.0
        ]
    )
    report=backtest_regime_service(
        prices,
        minimum_history=4,
        step=2
    )
    payload=report.to_dict()
    assert len(payload["observations"])==3
    assert set(payload["regime_counts"])=={
        "calm",
        "normal",
        "stressed"
    }