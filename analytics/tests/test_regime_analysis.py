from datetime import date
import numpy as np
from riskforge.data.models import HistoricalPriceSeries
from riskforge.data.instruments import Instrument
from riskforge.regime_analysis import RegimeAnalysisService
class FakeProvider:
    def search(self, symbol: str):
        return [
            Instrument(
                symbol="IBM",
                name="International Business Machines",
                instrument_type="equity",
                exchange="United States",
                currency="USD"
            )
        ]
    def history(
        self,
        instrument: Instrument,
        start: date,
        end: date
    ):
        return HistoricalPriceSeries(
            symbol=instrument.symbol,
            dates=[
                "2025-01-01",
                "2025-01-02",
                "2025-01-03",
                "2025-01-04"
            ],
            closes=np.asarray(
                [100.0, 101.0, 102.0, 103.0]
            )
        )
def test_regime_analysis_loads_history():
    service=RegimeAnalysisService(
        FakeProvider()
    )
    symbol,result=service.analyze(
        "IBM",
        date(2025, 1, 1),
        date(2025, 1, 4)
    )
    assert symbol=="IBM"
    assert result.regime=="calm"
    assert result.confidence>=0.60
def test_regime_analysis_rejects_unknown_symbol():
    service=RegimeAnalysisService(
        FakeProvider()
    )
    try:
        service.analyze(
            "UNKNOWN",
            date(2025, 1, 1),
            date(2025, 1, 4)
        )
        assert False
    except KeyError as error:
        assert "instrument not found" in str(error)