from datetime import date
import numpy as np
from .http_client import UrllibJsonClient
from .instruments import Instrument
from .models import HistoricalPriceSeries
class TwelveDataProvider:
    def __init__(
        self,
        api_key: str,
        client=None
    ):
        if not api_key:
            raise ValueError(
                "Twelve Data API key is required"
            )
        self._api_key=api_key
        self._client=client or UrllibJsonClient(
            "https://api.twelvedata.com"
        )
    def search(
        self,
        query: str,
        instrument_type: str|None=None
    )->list[Instrument]:
        payload=self._client.get_json(
            "symbol_search",
            {
                "symbol": query,
                "apikey": self._api_key
            }
        )
        self._check_response(payload)
        results=payload.get(
            "data",
            payload.get("results", [])
        )
        instruments=[]
        for item in results:
            item_type=self._instrument_type(
                item.get("type", "equity")
            )
            if instrument_type and item_type!=instrument_type:
                continue
            instruments.append(
                Instrument(
                    item.get("symbol", ""),
                    item.get(
                        "instrument_name",
                        item.get("name", "")
                    ),
                    item_type,
                    item.get(
                        "exchange",
                        item.get("country", "")
                    ),
                    item.get("currency", "")
                )
            )
        return [item for item in instruments if item.symbol]
    def history(
        self,
        instrument: Instrument,
        start: date|None=None,
        end: date|None=None
    )->HistoricalPriceSeries:
        params={
            "symbol": self._history_symbol(instrument),
            "interval": "1day",
            "apikey": self._api_key
        }
        if instrument.exchange:
            params["exchange"]=instrument.exchange
        if start:
            params["start_date"]=start.isoformat()
        if end:
            params["end_date"]=end.isoformat()
        payload=self._client.get_json(
            "time_series",
            params
        )
        self._check_response(payload)
        rows=[]
        for item in payload.get("values", []):
            date_text=item.get("datetime", "")[:10]
            try:
                current_date=date.fromisoformat(date_text)
            except ValueError:
                continue
            if start and current_date<start:
                continue
            if end and current_date>end:
                continue
            rows.append(
                (
                    current_date.isoformat(),
                    float(item["close"])
                )
            )
        rows.sort(key=lambda row: row[0])
        if not rows:
            raise ValueError(
                "no Twelve Data historical prices found"
            )
        return HistoricalPriceSeries(
            instrument.symbol,
            [row[0] for row in rows],
            np.asarray(
                [row[1] for row in rows],
                dtype=float
            )
        )
    @staticmethod
    def _instrument_type(value: str)->str:
        normalized=value.strip().lower().replace(
            " ", "_"
        )
        if "fund" in normalized:
            return "mutual_fund"
        if "etf" in normalized:
            return "etf"
        return "equity"
    @staticmethod
    def _check_response(payload):
        if payload.get("status")=="error":
            raise RuntimeError(
                payload.get(
                    "message",
                    "Twelve Data request failed"
                )
            )
        if "code" in payload and "message" in payload:
            raise RuntimeError(payload["message"])
    @staticmethod
    def _history_symbol(instrument: Instrument)->str:
        symbol=instrument.symbol.strip()
        exchange=instrument.exchange.strip().upper()
        if ":" in symbol or "/" in symbol or not exchange:
            return symbol
        if exchange in {"XNSE","NSE"}:
            return f"{symbol}:NSE"
        if exchange in {"XBOM","BSE"}:
            return f"{symbol}:BSE"
        return symbol