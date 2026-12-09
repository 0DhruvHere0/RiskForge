from collections.abc import Generator
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from .auth import decode_access_token
from .db_models import User
bearer_scheme=HTTPBearer(
    auto_error=False
)
def create_current_user_dependency(
    session_factory: sessionmaker[Session]
):
    def get_session()->Generator[Session, None, None]:
        session=session_factory()
        try:
            yield session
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
    return current_user