"""Frontend application configuration."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from .base import ConfigModel

class FrontendSettings(ConfigModel):
    """Configuration for the Albus reference web application."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    enabled: bool = Field(
        default=True,
        description="Enable the frontend during local application startup.",
    )

    host: Annotated[
        str,
        Field(min_length=1),
    ] = "127.0.0.1"

    port: Annotated[
        int,
        Field(ge=1, le=65535),
    ] = 3000