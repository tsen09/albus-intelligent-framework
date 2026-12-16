"""Exceptions for the cache domain."""

from .base import AlbusError


class CacheError(AlbusError):
    """A cache operation failed."""

    code = "cache.error"
    public_message = "A cache operation failed."


class CacheConnectionError(CacheError):
    """The cache is temporarily unavailable."""

    code = "cache.connection"
    public_message = "The cache is temporarily unavailable."
    retryable = True


class CacheReadError(CacheError):
    """A cached value could not be read."""

    code = "cache.read"
    public_message = "A cached value could not be read."


class CacheWriteError(CacheError):
    """A value could not be cached."""

    code = "cache.write"
    public_message = "A value could not be cached."


class CacheInvalidationError(CacheError):
    """A cached value could not be invalidated."""

    code = "cache.invalidation"
    public_message = "A cached value could not be invalidated."
