"""Albus's validated settings and process-local configuration cache."""

from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from typing import Any, Self

from pydantic import Field, PrivateAttr, SecretStr, ValidationError, model_validator

from .enums import Environment
from .loader import ConfigurationError, read_sources
from .schemas import (
    ApplicationSettings,
    ConfigModel,
    DatabaseSettings,
    FrontendSettings,
    LeadAgentSettings,
    LLMSettings,
    LoggingSettings,
    ModelProfile,
    Name,
    SubagentSettings,
)
from .schemas.agent_settings import AgentSettings

LEAD_AGENT_NAME = "albus_lead"


class Settings(ConfigModel):
    """Validated application-wide configuration for Albus."""

    environment: Environment
    application: ApplicationSettings
    frontend: FrontendSettings = Field(default_factory=FrontendSettings)
    database: DatabaseSettings
    logging: LoggingSettings
    llm: LLMSettings

    lead_agent: LeadAgentSettings
    subagents: dict[Name, SubagentSettings] = Field(default_factory=dict)

    # Provider credentials are excluded from model serialization.
    _api_keys: dict[str, SecretStr] = PrivateAttr(default_factory=dict)

    @property
    def agents(self) -> dict[str, AgentSettings]:
        """Return only top-level agents."""
        return {LEAD_AGENT_NAME: self.lead_agent}

    @property
    def all_agents(self) -> dict[str, AgentSettings]:
        """Combine top-level agents and subagents, including disabled entries."""
        return {**self.agents, **self.subagents}

    @model_validator(mode="after")
    def validate_routes(self) -> Self:
        """Validate agent identities, model profiles and provider routing."""
        if self.environment == Environment.TESTING and self.llm.allow_remote:
            raise ConfigurationError("Testing requires llm.allow_remote=false")

        if LEAD_AGENT_NAME in self.subagents:
            raise ConfigurationError(
                f"'{LEAD_AGENT_NAME}' is reserved for the lead agent"
            )

        for name, subagent in self.subagents.items():
            if subagent.name != name:
                raise ConfigurationError(
                    f"subagents.{name}.name must match its configuration key '{name}'"
                )

        for name, profile in self.llm.profiles.items():
            if profile.provider not in self.llm.providers:
                raise ConfigurationError(
                    f"Unknown provider '{profile.provider}' for llm.profiles.{name}"
                )

        for name, agent in self.all_agents.items():
            profile = self.llm.profiles.get(agent.model_profile)
            config_path = (
                "lead_agent" if name == LEAD_AGENT_NAME else f"subagents.{name}"
            )
            if profile is None:
                raise ConfigurationError(
                    f"Unknown model_profile '{agent.model_profile}' for {config_path}"
                )

            if agent.enabled and not self.llm.allow_remote and profile.provider != "mock":
                raise ConfigurationError(
                    f"Only mock models are allowed for {config_path} "
                    "when remote calls are disabled"
                )

        return self

    def agent_for(self, agent_name: str) -> AgentSettings:
        """Resolve an enabled top-level agent or subagent."""
        agent = self.all_agents.get(agent_name)
        if agent is None:
            raise ConfigurationError(f"Unknown agent '{agent_name}'")
        if not agent.enabled:
            raise ConfigurationError(f"Agent '{agent_name}' is disabled")
        return agent

    def model_for(self, agent_name: str) -> ModelProfile:
        """Resolve the model profile assigned to an enabled agent or subagent."""
        agent = self.agent_for(agent_name)
        profile = self.llm.profiles.get(agent.model_profile)
        if profile is None:
            raise ConfigurationError(
                f"Unknown model profile '{agent.model_profile}' for agent '{agent_name}'"
            )
        return profile

    def api_key_for(self, agent_name: str) -> SecretStr | None:
        """Return the provider credential, or None for a mock provider."""
        provider = self.model_for(agent_name).provider
        if provider == "mock":
            return None
        if provider not in self._api_keys:
            raise ConfigurationError(f"No credential loaded for provider '{provider}'")
        return self._api_keys[provider]


def load_settings(
    *,
    config_dir: str | Path | None = None,
    env_file: str | Path | None = None,
    environ: Mapping[str, str] | None = None,
    overrides: Mapping[str, Any] | None = None,
) -> Settings:
    """Load an uncached snapshot. An explicit environ replaces os.environ."""
    data, variables = read_sources(
        config_dir=config_dir,
        env_file=env_file,
        environ=environ,
        overrides=overrides,
    )

    try:
        settings = Settings.model_validate(data)
    except ValidationError as exc:
        errors = []
        # Exclude raw configuration inputs from validation output.
        for error in exc.errors(
            include_input=False, include_url=False, include_context=False
        ):
            path = ".".join(map(str, error["loc"])) or "settings"
            errors.append(f"{path} — {error['msg']}")
        raise ConfigurationError(
            "Invalid Albus configuration\n" + "\n".join(errors)
        ) from None

    # Load credentials once per provider across both registries.
    for name, agent in settings.all_agents.items():
        if not agent.enabled:
            continue

        provider = settings.llm.profiles[agent.model_profile].provider
        if provider == "mock" or provider in settings._api_keys:
            continue

        key_name = settings.llm.providers[provider].api_key_env
        if not key_name:
            raise ConfigurationError(f"Set llm.providers.{provider}.api_key_env")

        key = variables.get(key_name, "").strip()
        if not key:
            raise ConfigurationError(f"Missing {key_name} required by agent '{name}'")

        settings._api_keys[provider] = SecretStr(key)

    return settings


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cache settings per process. Reset with get_settings.cache_clear()."""
    return load_settings()
