from datetime import date
from datetime import timedelta
import numpy as np
import yfinance as yf
from .instruments import Instrument
from .models import HistoricalPriceSeries
class YFinanceProvider:
    def history(
        self,
        instrument: Instrument,
        start: date|None=None,
        end: date|None=None
    )->HistoricalPriceSeries:
        ticker=self._ticker(instrument)
        history=yf.Ticker(ticker).history(
            start=start,
            end=end+timedelta(days=1) if end else None,
            auto_adjust=False,
            actions=False
        )
        if history.empty or "Close" not in history:
            raise ValueError(
                f"no yfinance historical prices found for {ticker}"
            )
        closes=history["Close"]
        if hasattr(closes, "iloc") and len(getattr(closes, "shape", ()))>1:
            closes=closes.iloc[:,0]
        dates=[
            item.date().isoformat()
            for item in history.index
        ]
        values=np.asarray(
            closes.to_numpy(dtype=float),
            dtype=float
        )
        valid=np.isfinite(values)
        dates=[
            item
            for item,keep in zip(dates,valid)
            if keep
        ]
        values=values[valid]
        if len(values)==0:
            raise ValueError(
                f"no valid yfinance prices found for {ticker}"
            )
        return HistoricalPriceSeries(
            instrument.symbol,
            dates,
            values
        )
    @staticmethod
    def _ticker(instrument: Instrument)->str:
        symbol=instrument.symbol.strip()
        exchange=instrument.exchange.strip().upper()
        if exchange in {"NSE","XNSE"}:
            return f"{symbol}.NS"
        if exchange in {"BSE","XBOM","BOM"}:
            return f"{symbol}.BO"
        return symbol