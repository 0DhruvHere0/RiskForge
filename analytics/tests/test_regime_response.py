from riskforge.regime_models import RegimeFeatures
from riskforge.regime_models import RegimeResult
from riskforge.regime_response import RegimeResponse
def test_regime_response_contains_analysis_fields():
    result=RegimeResult(
        regime="normal",
        confidence=0.72,
        features=RegimeFeatures(
            annualized_return=0.08,
            annualized_volatility=0.20,
            maximum_drawdown=-0.15,
            momentum=0.04,
            observation_count=100
        ),
        drivers=("mixed market indicators",)
    )
    response=RegimeResponse.from_result(
        "IBM",
        result
    )
    assert response.symbol=="IBM"
    assert response.regime=="normal"
    assert response.confidence==0.72
    assert response.features[
        "annualized_volatility"
    ]==0.20
    assert response.drivers==[
        "mixed market indicators"
    ]