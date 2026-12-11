"""Document extraction subpackage."""

from text_analyzer.extraction.loader import (
    DEFAULT_MAX_FILE_SIZE_BYTES,
    SUPPORTED_EXTENSIONS,
    extract_text_from_docx,
    extract_text_from_pdf,
    extract_text_from_txt,
    load_document,
    validate_file,
)

__all__ = [
    "DEFAULT_MAX_FILE_SIZE_BYTES",
    "SUPPORTED_EXTENSIONS",
    "extract_text_from_docx",
    "extract_text_from_pdf",
    "extract_text_from_txt",
    "load_document",
    "validate_file",
]
