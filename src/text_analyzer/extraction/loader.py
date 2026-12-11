"""Document text extraction for PDF, DOCX, and TXT files."""

from pathlib import Path

from docx import Document
from pypdf import PdfReader

from text_analyzer.exceptions import (
    DocumentReadError,
    EmptyDocumentError,
    UnsupportedFormatError,
)

SUPPORTED_EXTENSIONS: frozenset[str] = frozenset({".pdf", ".docx", ".txt"})
DEFAULT_MAX_FILE_SIZE_BYTES: int = 10 * 1024 * 1024  # 10 MB
_TXT_ENCODINGS: tuple[str, ...] = ("utf-8-sig", "cp1252")


def validate_file(
    file_path: str | Path,
    max_size_bytes: int = DEFAULT_MAX_FILE_SIZE_BYTES,
) -> Path:
    """Validate that a file exists, is readable as a supported type, and fits size limits."""
    path = Path(file_path)
    if not path.exists():
        raise DocumentReadError(f"File not found: {path}")
    if not path.is_file():
        raise DocumentReadError(f"Path is not a regular file: {path}")

    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise UnsupportedFormatError(
            f"Unsupported file format '{extension or '(none)'}'. Supported formats: {supported}"
        )

    try:
        file_size = path.stat().st_size
    except OSError as exc:
        raise DocumentReadError(f"Unable to inspect file '{path.name}': {exc}") from exc

    if file_size == 0:
        raise EmptyDocumentError(f"The file '{path.name}' is empty.")

    if file_size > max_size_bytes:
        max_mb = max_size_bytes / (1024 * 1024)
        raise DocumentReadError(
            f"File '{path.name}' exceeds the {max_mb:.1f} MB size limit."
        )

    return path


def extract_text_from_pdf(file_path: str | Path) -> str:
    """Extract selectable text from a PDF file.

    Does not perform OCR on scanned or image-only PDFs.
    """
    path = Path(file_path)
    try:
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            decrypt_status = reader.decrypt("")
            if decrypt_status == 0:
                raise DocumentReadError(
                    f"PDF '{path.name}' is password-protected and cannot be read."
                )

        page_texts: list[str] = []
        for page in reader.pages:
            extracted = page.extract_text() or ""
            if extracted.strip():
                page_texts.append(extracted.strip())
    except DocumentReadError:
        raise
    except Exception as exc:
        raise DocumentReadError(f"Failed to read PDF '{path.name}': {exc}") from exc

    combined = "\n".join(page_texts).strip()
    if not combined:
        raise EmptyDocumentError(
            f"No selectable text was found in PDF '{path.name}'. "
            "It may be blank or a scanned/image-only PDF (OCR is not supported)."
        )
    return combined


def extract_text_from_docx(file_path: str | Path) -> str:
    """Extract text from paragraphs and tables in a DOCX file."""
    path = Path(file_path)
    try:
        doc = Document(str(path))
        parts: list[str] = []

        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text:
                parts.append(text)

        for table in doc.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_cells:
                    parts.append(" ".join(row_cells))
    except Exception as exc:
        raise DocumentReadError(f"Failed to read DOCX file '{path.name}': {exc}") from exc

    combined = "\n".join(parts).strip()
    if not combined:
        raise EmptyDocumentError(f"No readable text was found in DOCX file '{path.name}'.")
    return combined


def extract_text_from_txt(file_path: str | Path) -> str:
    """Extract text from a plain text file using UTF-8 with Western fallback."""
    path = Path(file_path)
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise DocumentReadError(f"Failed to read text file '{path.name}': {exc}") from exc

    if b"\x00" in raw_bytes:
        raise DocumentReadError(
            f"File '{path.name}' appears to contain binary data rather than plain text."
        )

    decoded: str | None = None
    for encoding in _TXT_ENCODINGS:
        try:
            decoded = raw_bytes.decode(encoding)
            break
        except UnicodeDecodeError:
            continue

    if decoded is None:
        raise DocumentReadError(
            f"Could not decode '{path.name}' as UTF-8 or Windows-1252 text."
        )

    cleaned = decoded.strip()
    if not cleaned:
        raise EmptyDocumentError(f"The text file '{path.name}' is empty.")
    return cleaned


def load_document(
    file_path: str | Path,
    max_size_bytes: int = DEFAULT_MAX_FILE_SIZE_BYTES,
) -> str:
    """Validate and extract text from a supported document (.pdf, .docx, .txt)."""
    path = validate_file(file_path, max_size_bytes=max_size_bytes)
    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(path)
    if extension == ".docx":
        return extract_text_from_docx(path)
    if extension == ".txt":
        return extract_text_from_txt(path)

    raise UnsupportedFormatError(f"Unsupported file format: {extension}")
