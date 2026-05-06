from pydantic import EmailStr, Field

from app.schemas.common import CamelModel


class RegisterRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)


class LoginRequest(CamelModel):
    email: EmailStr
    password: str


class TokenUser(CamelModel):
    id: int
    email: str
    first_name: str
    last_name: str
    profile_pic_url: str | None = None


class AuthResponse(CamelModel):
    access_token: str
    expires_in: int
    user: TokenUser