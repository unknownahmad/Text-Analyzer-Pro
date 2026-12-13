"""Custom exceptions for Text Analyzer Pro."""


class TextAnalyzerError(Exception):
    """Base exception for all application errors."""


class DocumentReadError(TextAnalyzerError):
    """Raised when a document cannot be found, opened, or decoded."""


class UnsupportedFormatError(DocumentReadError):
    """Raised when a document has an unsupported file extension."""


class EmptyDocumentError(DocumentReadError):
    """Raised when a document or text input contains no analyzable text."""


class AnalysisError(TextAnalyzerError):
    """Raised when text analysis fails or receives invalid arguments."""


class ExportError(TextAnalyzerError):
    """Raised when exporting an analysis report to disk fails."""
