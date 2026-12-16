"""Exceptions for the database domain."""

from .base import AlbusError


class DatabaseError(AlbusError):
    """A database operation failed."""

    code = "database.error"
    public_message = "A database operation failed."


class DatabaseConnectionError(DatabaseError):
    """The database is temporarily unavailable."""

    code = "database.connection"
    public_message = "The database is temporarily unavailable."
    retryable = True


class DatabasePoolTimeoutError(DatabaseError):
    """No database connection became available in time."""

    code = "database.pool_timeout"
    public_message = "No database connection became available in time."
    retryable = True


class DatabaseQueryError(DatabaseError):
    """The database query failed."""

    code = "database.query"
    public_message = "The database query failed."


class DatabaseTimeoutError(DatabaseError):
    """The database operation timed out."""

    code = "database.timeout"
    public_message = "The database operation timed out."
    retryable = True


class DatabaseIntegrityError(DatabaseError):
    """The operation violates a data constraint."""

    code = "database.integrity"
    public_message = "The operation violates a data constraint."


class DatabaseTransactionError(DatabaseError):
    """The database transaction failed."""

    code = "database.transaction"
    public_message = "The database transaction failed."


class DatabaseMigrationError(DatabaseError):
    """The database migration failed."""

    code = "database.migration"
    public_message = "The database migration failed."
