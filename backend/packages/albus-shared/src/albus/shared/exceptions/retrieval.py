"""Exceptions for the retrieval domain."""

from .base import AlbusError


class RetrievalError(AlbusError):
    """A knowledge retrieval operation failed."""

    code = "retrieval.error"
    public_message = "A knowledge retrieval operation failed."


class EmbeddingGenerationError(RetrievalError):
    """The embedding could not be generated."""

    code = "retrieval.embedding_generation"
    public_message = "The embedding could not be generated."


class EmbeddingDimensionError(RetrievalError):
    """The embedding dimensions are incompatible."""

    code = "retrieval.embedding_dimension"
    public_message = "The embedding dimensions are incompatible."


class VectorStoreError(RetrievalError):
    """A vector store operation failed."""

    code = "retrieval.vector_store"
    public_message = "A vector store operation failed."


class RetrievalTimeoutError(RetrievalError):
    """The knowledge search timed out."""

    code = "retrieval.timeout"
    public_message = "The knowledge search timed out."
    retryable = True


class RerankingError(RetrievalError):
    """The search results could not be ranked."""

    code = "retrieval.reranking"
    public_message = "The search results could not be ranked."
