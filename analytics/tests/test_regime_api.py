from datetime import date
import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient
from riskforge.data.instruments import Instrument
from riskforge.data.models import HistoricalPriceSeries
from riskforge.regime_analysis import RegimeAnalysisService
from riskforge.regime_api import create_regime_router
class FakeProvider:
    def search(self, query: str):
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
def test_regime_endpoint_returns_analysis():
    app=FastAPI()
    app.include_router(
        create_regime_router(
            RegimeAnalysisService(
                FakeProvider()
            )
        )
    )
    client=TestClient(app)
    response=client.get(
        "/instruments/IBM/regime",
        params={
            "start": "2025-01-01",
            "end": "2025-01-04"
        }
    )
    assert response.status_code==200
    payload=response.json()
    assert payload["symbol"]=="IBM"
    assert payload["regime"]=="calm"
    assert payload["confidence"]>=0.60
    assert payload["drivers"]
def test_regime_endpoint_rejects_unknown_symbol():
    app=FastAPI()
    app.include_router(
        create_regime_router(
            RegimeAnalysisService(
                FakeProvider()
            )
        )
    )
    client=TestClient(app)
    response=client.get(
        "/instruments/UNKNOWN/regime",
        params={
            "start": "2025-01-01",
            "end": "2025-01-04"
        }
    )
    assert response.status_code==404