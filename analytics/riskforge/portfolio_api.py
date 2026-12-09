from collections.abc import Generator
from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from .auth_dependencies import create_current_user_dependency
from .db_models import Portfolio
from .db_models import User
from .portfolio_repository import PortfolioRepository
from .portfolio_schemas import HoldingCreateRequest
from .portfolio_schemas import HoldingResponse
from .portfolio_schemas import PortfolioCreateRequest
from .portfolio_schemas import PortfolioResponse
def create_portfolio_router(
    session_factory: sessionmaker[Session]
)->APIRouter:
    router=APIRouter(
        prefix="/portfolios",
        tags=["portfolios"]
    )
    repository=PortfolioRepository()
    current_user=create_current_user_dependency(
        session_factory
    )
    def get_session()->Generator[Session, None, None]:
        session=session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    def serialize_portfolio(
        portfolio: Portfolio
    )->PortfolioResponse:
        return PortfolioResponse(
            id=portfolio.id,
            name=portfolio.name,
            base_currency=portfolio.base_currency,
            holdings=[
                HoldingResponse(
                    id=holding.id,
                    symbol=holding.symbol,
                    instrument_type=holding.instrument_type,
                    quantity=holding.quantity,
                    purchase_price=holding.purchase_price,
                    currency=holding.currency
                )
                for holding in portfolio.holdings
            ]
        )
    @router.get(
        "",
        response_model=list[PortfolioResponse]
    )
    def list_portfolios(
        user: User=Depends(current_user),
        session: Session=Depends(get_session)
    ):
        portfolios=repository.list_for_user(
            session,
            user.id
        )
        return [
            serialize_portfolio(
                portfolio
            )
            for portfolio in portfolios
        ]
    @router.post(
        "",
        response_model=PortfolioResponse,
        status_code=status.HTTP_201_CREATED
    )
    def create_portfolio(
        request: PortfolioCreateRequest,
        user: User=Depends(current_user),
        session: Session=Depends(get_session)
    ):
        portfolio=repository.create(
            session,
            user.id,
            request.name,
            request.base_currency
        )
        session.commit()
        return serialize_portfolio(
            portfolio
        )
    @router.post(
        "/{portfolio_id}/holdings",
        response_model=HoldingResponse,
        status_code=status.HTTP_201_CREATED
    )
    def add_holding(
        portfolio_id: int,
        request: HoldingCreateRequest,
        user: User=Depends(current_user),
        session: Session=Depends(get_session)
    ):
        portfolio=repository.get_for_user(
            session,
            portfolio_id,
            user.id
        )
        if portfolio is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="portfolio not found"
            )
        holding=repository.add_holding(
            session,
            portfolio,
            request.symbol,
            request.instrument_type,
            request.quantity,
            request.purchase_price,
            request.currency
        )
        session.commit()
        return HoldingResponse(
            id=holding.id,
            symbol=holding.symbol,
            instrument_type=holding.instrument_type,
            quantity=holding.quantity,
            purchase_price=holding.purchase_price,
            currency=holding.currency
        )
    return router