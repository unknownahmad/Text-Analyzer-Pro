"""Tests for TXT, DOCX, and PDF document extraction and validation."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from conftest import create_docx_file, create_pdf_file, create_txt_file
from text_analyzer.exceptions import (
    DocumentReadError,
    EmptyDocumentError,
    UnsupportedFormatError,
)
from text_analyzer.extraction.loader import (
    extract_text_from_pdf,
    load_document,
    validate_file,
)


def test_load_txt_utf8_and_cp1252_fallback(tmp_path: Path) -> None:
    utf8_file = create_txt_file(tmp_path / "utf8.txt", "Hello café!\nSecond line.")
    assert load_document(utf8_file) == "Hello café!\nSecond line."

    cp1252_file = tmp_path / "western.txt"
    cp1252_file.write_bytes("Café — quote’s test.".encode("cp1252"))
    assert "Café" in load_document(cp1252_file)


def test_load_txt_rejects_empty_binary_and_bad_encoding(tmp_path: Path) -> None:
    empty_file = create_txt_file(tmp_path / "empty.txt", "")
    with pytest.raises(EmptyDocumentError):
        load_document(empty_file)

    ws_file = create_txt_file(tmp_path / "whitespace.txt", "   \n\t ")
    with pytest.raises(EmptyDocumentError):
        load_document(ws_file)

    binary_file = tmp_path / "binary.txt"
    binary_file.write_bytes(b"abc\x00def")
    with pytest.raises(DocumentReadError, match="binary data"):
        load_document(binary_file)

    bad_bytes = tmp_path / "bad_bytes.txt"
    bad_bytes.write_bytes(b"\x81\x8d\x8f")
    with pytest.raises(DocumentReadError, match="decode"):
        load_document(bad_bytes)


def test_load_docx_paragraphs_tables_and_errors(tmp_path: Path) -> None:
    docx_file = create_docx_file(
        tmp_path / "report.docx",
        paragraphs=["Intro paragraph.", "Second paragraph."],
        tables=[[["Header1", "Header2"], ["Value1", "Value2"]]],
    )
    content = load_document(docx_file)
    assert "Intro paragraph." in content
    assert "Header1 Header2" in content
    assert "Value1 Value2" in content

    empty_docx = create_docx_file(tmp_path / "empty.docx", paragraphs=[""])
    with pytest.raises(EmptyDocumentError):
        load_document(empty_docx)

    corrupt_docx = tmp_path / "corrupt.docx"
    corrupt_docx.write_bytes(b"not a valid docx")
    with pytest.raises(DocumentReadError):
        load_document(corrupt_docx)


def test_load_pdf_selectable_text_blank_and_corrupted(tmp_path: Path) -> None:
    pdf_file = create_pdf_file(tmp_path / "sample.pdf", ["Hello PDF world.", "Page two text."])
    content = load_document(pdf_file)
    assert "Hello PDF world." in content
    assert "Page two text." in content

    blank_pdf = create_pdf_file(tmp_path / "blank.pdf", pages_text=None)
    with pytest.raises(EmptyDocumentError, match="OCR is not supported"):
        load_document(blank_pdf)

    corrupt_pdf = tmp_path / "corrupt.pdf"
    corrupt_pdf.write_bytes(b"not a valid pdf")
    with pytest.raises(DocumentReadError):
        load_document(corrupt_pdf)


def test_extract_pdf_handles_none_page_and_encrypted_pdf(tmp_path: Path) -> None:
    dummy_pdf = tmp_path / "dummy.pdf"
    dummy_pdf.write_bytes(b"%PDF-1.4")

    page_none = MagicMock()
    page_none.extract_text.return_value = None
    page_ok = MagicMock()
    page_ok.extract_text.return_value = "Recovered page text."
    mock_reader = MagicMock()
    mock_reader.is_encrypted = False
    mock_reader.pages = [page_none, page_ok]

    with patch("text_analyzer.extraction.loader.PdfReader", return_value=mock_reader):
        assert extract_text_from_pdf(dummy_pdf) == "Recovered page text."

    encrypted_reader = MagicMock()
    encrypted_reader.is_encrypted = True
    encrypted_reader.decrypt.return_value = 0
    with patch("text_analyzer.extraction.loader.PdfReader", return_value=encrypted_reader):
        with pytest.raises(DocumentReadError, match="password-protected"):
            extract_text_from_pdf(dummy_pdf)


def test_validate_file_missing_directory_extension_and_size(tmp_path: Path) -> None:
    with pytest.raises(DocumentReadError, match="not found"):
        load_document(tmp_path / "missing.txt")

    with pytest.raises(DocumentReadError, match="regular file"):
        load_document(tmp_path)

    unsupported = create_txt_file(tmp_path / "data.csv", "a,b,c")
    with pytest.raises(UnsupportedFormatError):
        load_document(unsupported)

    large_txt = create_txt_file(tmp_path / "large.txt", "a" * 200)
    with pytest.raises(DocumentReadError, match="size limit"):
        validate_file(large_txt, max_size_bytes=50)
