from pydantic import BaseModel
class InstrumentQuoteResponse(BaseModel):
    symbol: str
    provider_symbol: str
    price: float
    currency: str
    exchange: str
    source: str
    as_of: str