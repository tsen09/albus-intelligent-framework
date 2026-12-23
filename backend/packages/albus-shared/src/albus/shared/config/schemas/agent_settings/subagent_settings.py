"""Runtime configuration for Albus subagents."""

from pydantic import ConfigDict, Field, PositiveInt, field_validator

from .base import AgentSettings
from albus.shared.config.schemas.base import Name
from albus.shared.config.schemas.prompt_settings import PromptOverlay


class SubagentSettings(AgentSettings):
    """The agent constructor supplies the delegation description."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)
    name: Name
    display_name: str | None = None
    description: str | None = Field(default=None, exclude=True)
    model_profile: Name
    system_prompt: str | None = None
    max_turns: PositiveInt = 50
    execution_timeout_seconds: PositiveInt = 900
    thinking_enabled: bool | None = None
    reasoning_effort: str | None = None
    tools: list[str] | None = None
    disallowed_tools: list[str] | None = Field(default_factory=lambda: ["task"])
    skills: list[str] | None = None
    prompt_overlay: PromptOverlay = Field(default_factory=PromptOverlay)

    @field_validator("display_name")
    @classmethod
    def _validate_display_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value.strip():
            raise ValueError("display_name cannot be blank")
        return value.strip()

    @field_validator("tools", "disallowed_tools", "skills")
    @classmethod
    def _normalize_string_lists(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return list(dict.fromkeys(item.strip() for item in value if item.strip()))
