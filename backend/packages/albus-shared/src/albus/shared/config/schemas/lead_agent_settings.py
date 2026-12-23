"""Lead agent configuration settings."""

import os
from pydantic import Field, NonNegativeInt, PositiveInt, field_validator
from .base import ConfigModel, Name
from .prompt_settings import PromptOverlay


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


class LeadAgentSettings(AgentSettings):
    """Configuration for the top-level orchestrating lead agent."""

    # Overrides with lead-agent-scoped env vars and defaults
    model_profile: Name = Field(
        default_factory=lambda: _env_optional_str("LEAD_AGENT_MODEL_PROFILE") or "default",
    )
    max_tool_calls: NonNegativeInt = Field(
        default_factory=lambda: _env_int("LEAD_AGENT_MAX_TOOL_CALLS", 100, minimum=0),
    )
    execution_timeout_seconds: PositiveInt = Field(
        default_factory=lambda: _env_int("LEAD_AGENT_EXECUTION_TIMEOUT_SECONDS", 1800, minimum=1),
    )

    # Lead-agent orchestration & runtime knobs
    system_prompt: str | None = Field(default=None)
    max_turns: PositiveInt = Field(
        default_factory=lambda: _env_int("LEAD_AGENT_MAX_TURNS", 150, minimum=1),
    )
    thinking_enabled: bool | None = Field(
        default_factory=lambda: _env_optional_bool("LEAD_AGENT_THINKING_ENABLED"),
    )
    reasoning_effort: str | None = Field(
        default_factory=lambda: _env_optional_str("LEAD_AGENT_REASONING_EFFORT"),
    )

    # Delegation / subagent controls
    subagents_enabled: bool = Field(
        default_factory=lambda: _env_bool("LEAD_AGENT_SUBAGENTS_ENABLED", True),
    )
    max_concurrent_subagents: PositiveInt = Field(
        default_factory=lambda: _env_int("LEAD_AGENT_MAX_CONCURRENT_SUBAGENTS", 3, minimum=1),
    )

    # Tool & skill scoping (None = all enabled, [] = none)
    tools: list[str] | None = Field(default=None)
    disallowed_tools: list[str] | None = Field(default=None)
    skills: list[str] | None = Field(default=None)

    prompt_overlay: PromptOverlay = Field(default_factory=PromptOverlay)

    @field_validator("tools", "disallowed_tools", "skills")
    @classmethod
    def _normalize_string_lists(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        cleaned = [item.strip() for item in value if item and item.strip()]
        return list(dict.fromkeys(cleaned))