"""Exceptions for the llm domain."""

from .base import AlbusError


class LLMError(AlbusError):
    """A language model operation failed."""

    code = "llm.error"
    public_message = "A language model operation failed."


class LLMTimeoutError(LLMError):
    """The language model request timed out."""

    code = "llm.timeout"
    public_message = "The language model request timed out."
    retryable = True


class LLMRateLimitError(LLMError):
    """The model request limit was reached."""

    code = "llm.rate_limit"
    public_message = "The model request limit was reached."
    retryable = True


class LLMProviderUnavailableError(LLMError):
    """The model provider is temporarily unavailable."""

    code = "llm.provider_unavailable"
    public_message = "The model provider is temporarily unavailable."
    retryable = True


class LLMAuthenticationError(LLMError):
    """The model service could not authenticate."""

    code = "llm.authentication"
    public_message = "The model service could not authenticate."


class LLMModelNotFoundError(LLMError):
    """The requested model is unavailable."""

    code = "llm.model_not_found"
    public_message = "The requested model is unavailable."


class LLMContextWindowOverflowError(LLMError):
    """The input exceeds the model context window."""

    code = "llm.context_window_overflow"
    public_message = "The input exceeds the model context window."


class LLMInvalidResponseError(LLMError):
    """The model response could not be validated."""

    code = "llm.invalid_response"
    public_message = "The model response could not be validated."


class LLMContentFilterError(LLMError):
    """The model could not process this request."""

    code = "llm.content_filter"
    public_message = "The model could not process this request."


class LLMStreamingError(LLMError):
    """The model response stream was interrupted."""

    code = "llm.streaming"
    public_message = "The model response stream was interrupted."


class LLMMaxRetriesError(LLMError):
    """The model request exhausted its retry budget."""

    code = "llm.max_retries"
    public_message = "The model request exhausted its retry budget."


class LLMTokenBudgetExceededError(LLMError):
    """The token budget was exhausted."""

    code = "llm.token_budget_exceeded"
    public_message = "The token budget was exhausted."
