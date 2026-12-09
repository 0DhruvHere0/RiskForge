from decimal import Decimal
from pydantic import BaseModel
from pydantic import Field
class PortfolioCreateRequest(BaseModel):
    name: str=Field(
        min_length=1,
        max_length=120
    )
    base_currency: str=Field(
        min_length=3,
        max_length=3
    )
class HoldingCreateRequest(BaseModel):
    symbol: str=Field(
        min_length=1,
        max_length=32
    )
    instrument_type: str=Field(
        min_length=1,
        max_length=32
    )
    quantity: Decimal=Field(
        gt=0
    )
    purchase_price: Decimal=Field(
        gt=0
    )
    currency: str=Field(
        min_length=3,
        max_length=3
    )
class HoldingResponse(BaseModel):
    id: int
    symbol: str
    instrument_type: str
    quantity: Decimal
    purchase_price: Decimal
    currency: str
class PortfolioResponse(BaseModel):
    id: int
    name: str
    base_currency: str
    holdings: list[HoldingResponse]