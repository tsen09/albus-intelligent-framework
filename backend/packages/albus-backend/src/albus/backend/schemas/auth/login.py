"""JSON login contracts."""

from pydantic import EmailStr

from ..base import BaseRequest
from ..constraints import Credential
from ..users import UserResponse
from .token import RefreshTokenResponse


class LoginRequest(BaseRequest):
    email: EmailStr
    password: Credential


class LoginResponse(RefreshTokenResponse):
    user: UserResponse
