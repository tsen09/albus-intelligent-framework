"""Subagent configuration settings."""

from pydantic import Field, PositiveInt, field_validator

from .base import AgentSettings, Name


class SubagentSettings(AgentSettings):
    """Configuration for a specialized subagent within Albus."""

    # Subagent identity
    name: Name

    description: str = Field(
        min_length=1,
        description="When the lead agent should delegate to this subagent.",
    )

    # Execution defaults
    max_turns: PositiveInt = 50
    execution_timeout_seconds: PositiveInt = 900

    # Prevent recursive delegation by default
    disallowed_tools: list[str] | None = Field(
        default_factory=lambda: ["task"],
    )

    @field_validator("description")
    @classmethod
    def _validate_description(cls, value: str) -> str:
        """Validate and normalize the delegation description."""

        cleaned = value.strip()

        if not cleaned:
            raise ValueError(
                "Subagent description cannot be empty or whitespace-only."
            )

        return cleaned