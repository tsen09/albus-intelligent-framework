"""Password recovery and authenticated changes."""

from pydantic import EmailStr

from ..base import BaseRequest
from ..common import MessageResponse
from ..constraints import Credential, NewPassword


class ForgotPasswordRequest(BaseRequest):
    email: EmailStr


class ResetPasswordRequest(BaseRequest):
    token: Credential
    new_password: NewPassword


class ResetPasswordResponse(MessageResponse):
    """Confirmation after a successful reset."""


class ChangePasswordRequest(BaseRequest):
    current_password: Credential
    new_password: NewPassword
