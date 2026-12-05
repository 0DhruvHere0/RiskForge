from collections.abc import Generator
from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from .auth import decode_access_token
from .auth_schemas import LoginRequest
from .auth_schemas import RegisterRequest
from .auth_schemas import TokenResponse
from .auth_schemas import UserResponse
from .auth_service import AuthService
from .db_models import User
bearer_scheme=HTTPBearer(
    auto_error=False
)
def create_auth_router(
    session_factory: sessionmaker[Session],
    auth_service: AuthService|None=None
)->APIRouter:
    router=APIRouter(
        prefix="/auth",
        tags=["authentication"]
    )
    service=auth_service
    def get_session()->Generator[Session, None, None]:
        session=session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    def current_user(
        credentials: HTTPAuthorizationCredentials|None=Depends(
            bearer_scheme
        ),
        session: Session=Depends(get_session)
    )->User:
        if credentials is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="authentication required"
            )
        try:
            user_id=decode_access_token(
                credentials.credentials
            )
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=str(error)
            ) from error
        user=session.get(
            User,
            user_id
        )
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="user not found"
            )
        return user
    @router.post(
        "/register",
        response_model=TokenResponse,
        status_code=status.HTTP_201_CREATED
    )
    def register(
        request: RegisterRequest,
        session: Session=Depends(get_session)
    ):
        selected_service=service or AuthService()
        try:
            result=selected_service.register(
                session,
                request.email,
                request.password,
                request.display_name
            )
            session.commit()
        except ValueError as error:
            session.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(error)
            ) from error
        return TokenResponse(
            access_token=result.access_token,
            expires_in=result.expires_in
        )
    @router.post(
        "/login",
        response_model=TokenResponse
    )
    def login(
        request: LoginRequest,
        session: Session=Depends(get_session)
    ):
        selected_service=service or AuthService()
        try:
            result=selected_service.login(
                session,
                request.email,
                request.password
            )
        except ValueError as error:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=str(error)
            ) from error
        return TokenResponse(
            access_token=result.access_token,
            expires_in=result.expires_in
        )
    @router.get(
        "/me",
        response_model=UserResponse
    )
    def me(
        user: User=Depends(current_user)
    ):
        return UserResponse(
            id=user.id,
            email=user.email,
            display_name=user.display_name
        )
    return router