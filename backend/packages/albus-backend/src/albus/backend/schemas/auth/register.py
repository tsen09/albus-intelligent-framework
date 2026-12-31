"""Local account enrollment and email verification."""

from ..base import BaseRequest, BaseResponse
from ..constraints import Credential, NewPassword
from ..users import UserCreateRequest, UserResponse


class RegisterRequest(UserCreateRequest):
    password: NewPassword


class RegisterResponse(BaseResponse):
    user: UserResponse


class VerifyEmailRequest(BaseRequest):
    token: Credential
