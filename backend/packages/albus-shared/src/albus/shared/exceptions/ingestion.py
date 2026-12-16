"""Exceptions for the ingestion domain."""

from .base import AlbusError


class IngestionError(AlbusError):
    """A document ingestion operation failed."""

    code = "ingestion.error"
    public_message = "A document ingestion operation failed."


class UnsupportedDocumentError(IngestionError):
    """The document type is unsupported."""

    code = "ingestion.unsupported_document"
    public_message = "The document type is unsupported."


class DocumentParsingError(IngestionError):
    """The document could not be parsed."""

    code = "ingestion.document_parsing"
    public_message = "The document could not be parsed."


class OCRProcessingError(IngestionError):
    """Text extraction failed."""

    code = "ingestion.ocr_processing"
    public_message = "Text extraction failed."


class DocumentChunkingError(IngestionError):
    """The document could not be split into sections."""

    code = "ingestion.document_chunking"
    public_message = "The document could not be split into sections."


class DocumentIndexingError(IngestionError):
    """The document could not be indexed."""

    code = "ingestion.document_indexing"
    public_message = "The document could not be indexed."
