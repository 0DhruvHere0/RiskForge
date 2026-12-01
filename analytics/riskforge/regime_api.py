from datetime import date
from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from .regime_analysis import RegimeAnalysisService
from .regime_response import RegimeResponse
from .security import require_api_key
def create_regime_router(
    service: RegimeAnalysisService
)->APIRouter:
    router=APIRouter()
    @router.get(
        "/instruments/{symbol}/regime",
        response_model=RegimeResponse,
        dependencies=[Depends(require_api_key)]
    )
    def instrument_regime(
        symbol: str,
        start: date,
        end: date
    ):
        try:
            resolved_symbol,result=service.analyze(
                symbol,
                start,
                end
            )
        except KeyError as error:
            raise HTTPException(
                status_code=404,
                detail=str(error)
            ) from error
        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error
        return RegimeResponse.from_result(
            resolved_symbol,
            result
        )
    return router