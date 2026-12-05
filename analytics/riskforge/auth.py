from datetime import datetime
from datetime import timedelta
from datetime import timezone
import jwt
from jwt import InvalidTokenError
from pwdlib import PasswordHash
from .config import AuthConfig
from .config import load_auth_config
_password_hash=PasswordHash.recommended()
def hash_password(password: str)->str:
    if len(password)<8:
        raise ValueError(
            "password must contain at least 8 characters"
        )
    return _password_hash.hash(password)
def verify_password(
    password: str,
    password_hash: str
)->bool:
    return _password_hash.verify(
        password,
        password_hash
    )
def create_access_token(
    user_id: int,
    config: AuthConfig|None=None
)->str:
    selected_config=config or load_auth_config()
    now=datetime.now(
        timezone.utc
    )
    expires_at=now+timedelta(
        minutes=selected_config.access_token_minutes
    )
    payload={
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
        "type": "access"
    }
    return jwt.encode(
        payload,
        selected_config.jwt_secret,
        algorithm=selected_config.jwt_algorithm
    )
def decode_access_token(
    token: str,
    config: AuthConfig|None=None
)->int:
    selected_config=config or load_auth_config()
    try:
        payload=jwt.decode(
            token,
            selected_config.jwt_secret,
            algorithms=[
                selected_config.jwt_algorithm
            ]
        )
    except InvalidTokenError as error:
        raise ValueError(
            "invalid or expired access token"
        ) from error
    if payload.get("type")!="access":
        raise ValueError(
            "invalid access token type"
        )
    subject=payload.get("sub")
    if not isinstance(subject, str) or not subject.isdigit():
        raise ValueError(
            "access token subject is invalid"
        )
    return int(subject)