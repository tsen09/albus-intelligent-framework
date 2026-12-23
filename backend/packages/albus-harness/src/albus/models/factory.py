"""Create an agent model using the validated Albus provider route."""

from albus.shared.config.loader import ConfigurationError
from albus.shared.config.settings import Settings
from langchain_core.language_models import BaseChatModel


def build_model(settings: Settings, agent_name: str) -> BaseChatModel:
    """Build the client only when the agent is instantiated."""
    profile = settings.model_for(agent_name)
    if profile.provider != "openrouter":
        raise ConfigurationError(
            f"Unsupported {agent_name} provider '{profile.provider}'. "
            "Configure an OpenRouter model profile."
        )
    from langchain_openrouter import ChatOpenRouter

    key = settings.api_key_for(agent_name)
    if key is None:
        raise ConfigurationError(f"Missing OpenRouter credential for {agent_name}")

    provider = settings.llm.providers[profile.provider]
    options = {}
    if provider.base_url:
        options["base_url"] = str(provider.base_url)

    return ChatOpenRouter(
        api_key=key,
        model=profile.model,
        max_tokens=profile.max_output_tokens,
        max_retries=settings.llm.max_retries,
        timeout=max(1, round(settings.llm.timeout_seconds * 1000)),  # milliseconds
        temperature=getattr(profile, "temperature", 1.0),
        **options,
    )
