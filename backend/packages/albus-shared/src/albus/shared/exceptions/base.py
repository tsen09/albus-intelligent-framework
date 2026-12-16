"""Framework-wide exception contract with a transport-independent public payload."""

from typing import Any, ClassVar


class AlbusError(Exception):
    """Base for expected application failures across Albus packages.

    The positional message and context are diagnostic only. Use to_public_dict()
    for untrusted consumers. Retryability indicates a potentially transient
    failure and never authorizes replaying a side effect.
    """

    code: ClassVar[str] = "albus.error"
    public_message: ClassVar[str] = "The request could not be completed."
    retryable: ClassVar[bool] = False

    def __init__(
        self,
        message: str | None = None,
        *,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(self.public_message if message is None else message)
        self.context = dict(context or {})

    def to_public_dict(self) -> dict[str, str]:
        """Return stable public fields without diagnostics or chained exceptions."""
        return {"code": self.code, "message": self.public_message}
