from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from .db_models import Holding
from .db_models import Portfolio
class PortfolioRepository:
    def create(
        self,
        session: Session,
        user_id: int,
        name: str,
        base_currency: str="INR"
    )->Portfolio:
        portfolio=Portfolio(
            user_id=user_id,
            name=name.strip(),
            base_currency=base_currency.upper()
        )
        session.add(portfolio)
        session.flush()
        return portfolio
    def get_for_user(
        self,
        session: Session,
        portfolio_id: int,
        user_id: int
    )->Portfolio|None:
        statement=select(Portfolio).where(
            Portfolio.id==portfolio_id,
            Portfolio.user_id==user_id
        )
        return session.scalar(statement)
    def list_for_user(
        self,
        session: Session,
        user_id: int
    )->list[Portfolio]:
        statement=select(Portfolio).where(
            Portfolio.user_id==user_id
        ).order_by(
            Portfolio.id
        )
        return list(
            session.scalars(statement)
        )
    def add_holding(
        self,
        session: Session,
        portfolio: Portfolio,
        symbol: str,
        instrument_type: str,
        quantity: Decimal,
        purchase_price: Decimal,
        currency: str
    )->Holding:
        holding=Holding(
            portfolio_id=portfolio.id,
            symbol=symbol.strip().upper(),
            instrument_type=instrument_type.strip().lower(),
            quantity=Decimal(quantity),
            purchase_price=Decimal(purchase_price),
            currency=currency.strip().upper()
        )
        session.add(holding)
        session.flush()
        return holding
    def list_holdings(
        self,
        session: Session,
        portfolio_id: int
    )->list[Holding]:
        statement=select(Holding).where(
            Holding.portfolio_id==portfolio_id
        ).order_by(
            Holding.id
        )
        return list(
            session.scalars(statement)
        )