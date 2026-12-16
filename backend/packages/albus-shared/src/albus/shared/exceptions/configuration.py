"""Exceptions for the configuration domain."""

from .base import AlbusError


class ConfigurationError(AlbusError):
    """Configuration could not be loaded."""

    code = "configuration.error"
    public_message = "Configuration could not be loaded."


class MissingSettingError(ConfigurationError):
    """A required setting is missing."""

    code = "configuration.missing_setting"
    public_message = "A required setting is missing."


class InvalidSettingError(ConfigurationError):
    """A setting is invalid."""

    code = "configuration.invalid_setting"
    public_message = "A setting is invalid."


class ConfigurationFileError(ConfigurationError):
    """A configuration file could not be read."""

    code = "configuration.file"
    public_message = "A configuration file could not be read."
