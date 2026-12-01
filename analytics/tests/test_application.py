from datetime import date
import numpy as np
from fastapi.testclient import TestClient
from riskforge.application import create_application
from riskforge.data.instruments import Instrument
from riskforge.data.models import HistoricalPriceSeries
class FakeProvider:
    def search(self, query: str):
        return [
            Instrument(
                symbol="AAA",
                name="Test Asset",
                instrument_type="equity",
                exchange="Test",
                currency="USD"
            )
        ]
    def history(
        self,
        instrument,
        start: date,
        end: date
    ):
        symbol=(
            instrument.symbol
            if hasattr(instrument, "symbol")
            else instrument
        )
        return HistoricalPriceSeries(
            symbol=symbol,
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
def test_create_application_builds_health_endpoint():
    client=TestClient(
        create_application(
            FakeProvider()
        )
    )
    response=client.get(
        "/health"
    )
    assert response.status_code==200
    assert response.json()=={
        "status": "ok"
    }
def test_create_application_builds_regime_endpoint():
    client=TestClient(
        create_application(
            FakeProvider()
        )
    )
    response=client.get(
        "/instruments/AAA/regime",
        params={
            "start": "2025-01-01",
            "end": "2025-01-04"
        }
    )
    assert response.status_code==200
    payload=response.json()
    assert payload["symbol"]=="AAA"
    assert payload["regime"]=="calm"
    assert payload["drivers"]