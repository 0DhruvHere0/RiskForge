import pytest
from pydantic import ValidationError
from riskforge.auth_schemas import LoginRequest
from riskforge.auth_schemas import RegisterRequest
def test_register_request_accepts_valid_input():
    request=RegisterRequest(
        email="user@example.com",
        password="correct horse battery staple",
        display_name="Dhruv"
    )
    assert request.email=="user@example.com"
def test_login_request_accepts_valid_input():
    request=LoginRequest(
        email="user@example.com",
        password="correct horse battery staple"
    )
    assert request.password
def test_auth_requests_reject_short_passwords():
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="user@example.com",
            password="short"
        )
    with pytest.raises(ValidationError):
        LoginRequest(
            email="user@example.com",
            password="short"
        )