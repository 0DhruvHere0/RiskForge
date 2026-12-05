from pydantic import BaseModel
from pydantic import Field
class RegisterRequest(BaseModel):
    email: str=Field(
        min_length=5,
        max_length=320
    )
    password: str=Field(
        min_length=8,
        max_length=256
    )
    display_name: str|None=Field(
        default=None,
        max_length=120
    )
class LoginRequest(BaseModel):
    email: str=Field(
        min_length=5,
        max_length=320
    )
    password: str=Field(
        min_length=8,
        max_length=256
    )
class TokenResponse(BaseModel):
    access_token: str
    token_type: str="bearer"
    expires_in: int
class UserResponse(BaseModel):
    id: int
    email: str
    display_name: str|None