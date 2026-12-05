import pytest
from riskforge.auth import create_access_token
from riskforge.auth import decode_access_token
from riskforge.auth import hash_password
from riskforge.auth import verify_password
from riskforge.config import AuthConfig
def auth_config():
    return AuthConfig(
        jwt_secret="test-secret-with-at-least-32-characters",
        access_token_minutes=60,
        jwt_algorithm="HS256"
    )
def test_password_hash_can_be_verified():
    password="correct horse battery staple"
    password_hash=hash_password(password)
    assert password_hash!=password
    assert verify_password(
        password,
        password_hash
    ) is True
    assert verify_password(
        "wrong password",
        password_hash
    ) is False
def test_short_password_is_rejected():
    with pytest.raises(ValueError):
        hash_password("short")
def test_access_token_round_trip():
    token=create_access_token(
        42,
        auth_config()
    )
    assert decode_access_token(
        token,
        auth_config()
    )==42
def test_invalid_access_token_is_rejected():
    with pytest.raises(ValueError):
        decode_access_token(
            "not-a-real-token",
            auth_config()
        )