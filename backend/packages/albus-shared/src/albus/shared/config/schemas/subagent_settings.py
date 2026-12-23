"""Subagent configuration definitions."""

from collections.abc import Iterable
import os
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .prompt_settings import PromptOverlay

# if TYPE_CHECKING:
#     from deerflow.config.app_config import AppConfig

ReasoningEffort = Literal["low", "medium", "high"] | str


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


class SubagentSettings(BaseModel):
    """Configuration for a subagent."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)

    name: str = Field("Conversation Agent", min_length=1, description="Unique identifier for the subagent.")
    description: str = Field("Base Subagent to Maintain a Conversation with User", min_length=1, description="When to delegate to this subagent.")
    system_prompt: str | None = Field(default=None)
    tools: list[str] | None = Field(default=None)
    disallowed_tools: list[str] | None = Field(
        default_factory=lambda: ["task"],
        description="Tool names to deny; defaults to ['task'] to prevent recursive delegation.",
    )
    skills: list[str] | None = Field(default=None)
    model: str = Field(
        default_factory=lambda: _env_optional_str("SUBAGENT_MODEL") or "inherit",
        min_length=1,
    )
    thinking_enabled: bool | None = Field(
        default_factory=lambda: _env_optional_bool("SUBAGENT_THINKING_ENABLED"),
    )
    reasoning_effort: str | None = Field(
        default_factory=lambda: _env_optional_str("SUBAGENT_REASONING_EFFORT"),
    )
    max_turns: int = Field(
        default_factory=lambda: _env_int("SUBAGENT_MAX_TURNS", 50, minimum=1),
        ge=1,
    )
    timeout_seconds: int = Field(
        default_factory=lambda: _env_int("SUBAGENT_TIMEOUT_SECONDS", 900, minimum=1),
        ge=1,
    )
    prompt_overlay: PromptOverlay = Field(default_factory=PromptOverlay)

    @field_validator("name", "description", "model")
    @classmethod
    def _strip_required_strings(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty or whitespace-only.")
        return cleaned

    @field_validator("tools", "disallowed_tools", "skills")
    @classmethod
    def _normalize_string_lists(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        cleaned = [item.strip() for item in value if item and item.strip()]
        return list(dict.fromkeys(cleaned))


# def _default_model_name(app_config: "AppConfig") -> str:
#     if not app_config.models:
#         raise ValueError("No chat models are configured. Please configure at least one model in config.yaml.")
#     return app_config.models[0].name
#
#
# def resolve_subagent_model_name(
#     config: SubagentConfig,
#     parent_model: str | None,
#     *,
#     app_config: "AppConfig | None" = None,
# ) -> str:
#     """Resolve the effective model name a subagent should use."""
#     if config.model != "inherit":
#         return config.model
#
#     if parent_model is not None and parent_model.strip():
#         return parent_model.strip()
#
#     if app_config is None:
#         from deerflow.config import get_app_config
#
#         app_config = get_app_config()
#     return _default_model_name(app_config)
#
#
# def resolve_subagent_skills(
#     config: SubagentConfig,
#     parent_available_skills: Iterable[str] | None,
# ) -> list[str] | None:
#     """Resolve the effective subagent skill allowlist."""
#     if config.skills is not None:
#         return list(dict.fromkeys(config.skills))
#     if parent_available_skills is None:
#         return None
#     cleaned = [item.strip() for item in parent_available_skills if item and item.strip()]
#     return list(dict.fromkeys(cleaned))