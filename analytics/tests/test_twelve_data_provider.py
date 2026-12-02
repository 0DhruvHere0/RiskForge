from datetime import date
import numpy as np
from riskforge.data.instruments import Instrument
from riskforge.data.twelve_data_provider import TwelveDataProvider
class FakeTwelveClient:
    def get_json(self, endpoint, params):
        if endpoint=="symbol_search":
            return {
                "data":[
                    {
                        "symbol":"IBM",
                        "instrument_name":"International Business Machines",
                        "type":"Common Stock",
                        "exchange":"NYSE",
                        "currency":"USD"
                    }
                ]
            }
        return {
            "values":[
                {
                    "datetime":"2026-11-27",
                    "close":"248.08"
                },
                {
                    "datetime":"2026-11-25",
                    "close":"235.62"
                }
            ],
            "status":"ok"
        }
def test_twelve_data_search():
    provider=TwelveDataProvider(
        "test-key",
        FakeTwelveClient()
    )
    result=provider.search("IBM")
    assert result[0].symbol=="IBM"
    assert result[0].instrument_type=="equity"
def test_twelve_data_history():
    provider=TwelveDataProvider(
        "test-key",
        FakeTwelveClient()
    )
    result=provider.history(
        Instrument(
            "IBM",
            "International Business Machines",
            "equity",
            "NYSE",
            "USD"
        ),
        date(2026, 11, 25),
        date(2026, 11, 27)
    )
    assert result.dates==[
        "2026-11-25",
        "2026-11-27"
    ]
    np.testing.assert_allclose(
        result.closes,
        np.asarray([235.62, 248.08])
    )
