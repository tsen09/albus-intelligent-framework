import os
from pydantic import Field, NonNegativeInt, PositiveInt, field_validator
from albus.shared.config.schemas.base import ConfigModel, Name


def _env_int(name: str, default: int, *, minimum: int = 1) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from exc
    if value < minimum:
        raise ValueError(f"{name} must be >= {minimum}, got {value}")
    return value


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean string, got {raw!r}")


def _env_optional_bool(name: str) -> bool | None:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return None
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean string, got {raw!r}")


def _env_optional_str(name: str) -> str | None:
    raw = os.getenv(name)
    if raw is None:
        return None
    cleaned = raw.strip()
    return cleaned or None


class AgentSettings(ConfigModel):
    enabled: bool = Field(default_factory=lambda: _env_bool("AGENT_ENABLED", True))
    model_profile: Name = Field(default_factory=lambda: _env_optional_str("AGENT_MODEL_PROFILE") or "default")
    streaming_enabled: bool = Field(default_factory=lambda: _env_bool("AGENT_STREAMING_ENABLED", True))
    max_tool_calls: NonNegativeInt = Field(
        default_factory=lambda: _env_int("AGENT_MAX_TOOL_CALLS", 50, minimum=0),
    )
    execution_timeout_seconds: PositiveInt = Field(
        default_factory=lambda: _env_int("AGENT_EXECUTION_TIMEOUT_SECONDS", 1800, minimum=1),
    )
