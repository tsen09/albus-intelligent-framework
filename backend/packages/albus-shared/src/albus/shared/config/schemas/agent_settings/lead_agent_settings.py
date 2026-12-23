"""Lead agent configuration settings."""

from pydantic import Field, NonNegativeInt, PositiveInt, field_validator

from .base import AgentSettings, Name
from albus.shared.config.schemas.prompt_settings import PromptOverlay


class LeadAgentSettings(AgentSettings):
    """Configuration for the top-level orchestrating lead agent."""

    # Model and execution settings
    model_profile: Name

    max_tool_calls: NonNegativeInt = 100
    execution_timeout_seconds: PositiveInt = 1800

    # Agent runtime settings
    system_prompt: str | None = None

    max_turns: PositiveInt = 150

    thinking_enabled: bool | None = None
    reasoning_effort: str | None = None

    # Subagent orchestration
    subagents_enabled: bool = True

    max_concurrent_subagents: PositiveInt = 3

    # Tool and skill configuration
    # None = all available, [] = none
    tools: list[str] | None = None
    disallowed_tools: list[str] | None = None
    skills: list[str] | None = None

    # Prompt customization
    prompt_overlay: PromptOverlay = Field(
        default_factory=PromptOverlay
    )

    @field_validator("tools", "disallowed_tools", "skills")
    @classmethod
    def _normalize_string_lists(
        cls,
        value: list[str] | None,
    ) -> list[str] | None:
        """Remove whitespace, empty entries and duplicate names."""

        if value is None:
            return None

        cleaned = [
            item.strip()
            for item in value
            if item and item.strip()
        ]

        return list(dict.fromkeys(cleaned))