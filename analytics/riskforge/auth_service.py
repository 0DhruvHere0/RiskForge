from dataclasses import dataclass
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .auth import create_access_token
from .auth import hash_password
from .auth import verify_password
from .config import AuthConfig
from .config import load_auth_config
from .db_models import User
from .user_repository import UserRepository
@dataclass(frozen=True)
class AuthenticatedUser:
    user: User
    access_token: str
    expires_in: int
class AuthService:
    def __init__(
        self,
        user_repository: UserRepository|None=None,
        auth_config: AuthConfig|None=None
    ):
        self._users=user_repository or UserRepository()
        self._config=auth_config or load_auth_config()
    def register(
        self,
        session: Session,
        email: str,
        password: str,
        display_name: str|None=None
    )->AuthenticatedUser:
        normalized_email=email.strip().lower()
        if self._users.get_by_email(
            session,
            normalized_email
        ) is not None:
            raise ValueError(
                "email is already registered"
            )
        user=self._users.create(
            session,
            normalized_email,
            display_name.strip()
            if display_name
            else None
        )
        user.password_hash=hash_password(
            password
        )
        try:
            session.flush()
        except IntegrityError as error:
            session.rollback()
            raise ValueError(
                "email is already registered"
            ) from error
        return AuthenticatedUser(
            user=user,
            access_token=create_access_token(
                user.id,
                self._config
            ),
            expires_in=self._config.access_token_minutes*60
        )
    def login(
        self,
        session: Session,
        email: str,
        password: str
    )->AuthenticatedUser:
        user=self._users.get_by_email(
            session,
            email
        )
        if user is None or not user.password_hash:
            raise ValueError(
                "invalid email or password"
            )
        if not verify_password(
            password,
            user.password_hash
        ):
            raise ValueError(
                "invalid email or password"
            )
        return AuthenticatedUser(
            user=user,
            access_token=create_access_token(
                user.id,
                self._config
            ),
            expires_in=self._config.access_token_minutes*60
        )