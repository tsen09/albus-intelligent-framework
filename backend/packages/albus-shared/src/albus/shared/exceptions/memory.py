"""Exceptions for the memory domain."""

from .base import AlbusError


class MemoryStoreError(AlbusError):
    """A conversation memory operation failed."""

    code = "memory.error"
    public_message = "A conversation memory operation failed."


class MemoryReadError(MemoryStoreError):
    """Conversation memory could not be read."""

    code = "memory.memory_read"
    public_message = "Conversation memory could not be read."


class MemoryWriteError(MemoryStoreError):
    """Conversation memory could not be saved."""

    code = "memory.memory_write"
    public_message = "Conversation memory could not be saved."


class MemoryDeletionError(MemoryStoreError):
    """Conversation memory could not be removed."""

    code = "memory.memory_deletion"
    public_message = "Conversation memory could not be removed."
