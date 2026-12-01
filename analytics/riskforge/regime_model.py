from .regime_explanations import explain_regime
from .regime_models import RegimeFeatures
from .regime_models import RegimeResult
class MarketRegimeClassifier:
    def __init__(
        self,
        calm_volatility: float=0.15,
        stressed_volatility: float=0.35,
        stressed_drawdown: float=-0.25,
        stressed_momentum: float=-0.20
    ):
        self._calm_volatility=calm_volatility
        self._stressed_volatility=stressed_volatility
        self._stressed_drawdown=stressed_drawdown
        self._stressed_momentum=stressed_momentum
        if calm_volatility<0.0:
            raise ValueError(
                "calm_volatility must be non-negative"
            )
        if stressed_volatility<=calm_volatility:
            raise ValueError(
                "stressed_volatility must exceed calm_volatility"
            )
    def classify(
        self,
        features: RegimeFeatures
    )->RegimeResult:
        stressed_signals=0
        calm_signals=0
        if features.annualized_volatility>=self._stressed_volatility:
            stressed_signals+=1
        elif features.annualized_volatility<=self._calm_volatility:
            calm_signals+=1
        if features.maximum_drawdown<=self._stressed_drawdown:
            stressed_signals+=1
        elif features.maximum_drawdown>=-0.10:
            calm_signals+=1
        if features.momentum<=self._stressed_momentum:
            stressed_signals+=1
        elif features.momentum>=0.0:
            calm_signals+=1
        if stressed_signals>=2:
            regime="stressed"
            confidence=min(
                1.0,
                0.60+0.12*stressed_signals
            )
        elif calm_signals>=2:
            regime="calm"
            confidence=min(
                1.0,
                0.60+0.12*calm_signals
            )
        else:
            regime="normal"
            confidence=0.60
        return RegimeResult(
            regime=regime,
            confidence=confidence,
            features=features,
            drivers=explain_regime(
                regime,
                features
            )
        )