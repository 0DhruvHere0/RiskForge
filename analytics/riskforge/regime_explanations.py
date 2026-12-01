from .regime_models import RegimeFeatures
def explain_regime(
    regime: str,
    features: RegimeFeatures
)->tuple[str, ...]:
    drivers=[]
    if regime=="stressed":
        if features.annualized_volatility>=0.35:
            drivers.append(
                "elevated annualized volatility"
            )
        if features.maximum_drawdown<=-0.25:
            drivers.append(
                "significant portfolio drawdown"
            )
        if features.momentum<=-0.20:
            drivers.append(
                "negative price momentum"
            )
    elif regime=="calm":
        if features.annualized_volatility<=0.15:
            drivers.append(
                "low annualized volatility"
            )
        if features.maximum_drawdown>=-0.10:
            drivers.append(
                "limited historical drawdown"
            )
        if features.momentum>=0.0:
            drivers.append(
                "non-negative price momentum"
            )
    else:
        if 0.15<features.annualized_volatility<0.35:
            drivers.append(
                "moderate annualized volatility"
            )
        if -0.25<features.maximum_drawdown<-0.10:
            drivers.append(
                "moderate historical drawdown"
            )
        if -0.20<features.momentum<0.0:
            drivers.append(
                "mixed price momentum"
            )
    if not drivers:
        drivers.append(
            "mixed market indicators"
        )
    return tuple(drivers)