"""Shared pytest fixtures and temporary document builders."""

from pathlib import Path

import pytest
from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


@pytest.fixture
def sample_review_text() -> str:
    """Return representative mixed-sentiment product review text."""
    return (
        "The Nexus Pro X laptop is a bizarre mix of brilliance and baffling choices. "
        "The processing power is genuinely astonishing and handles data science smoothly. "
        "However, the battery life is terribly disappointing and frustrating. "
        "Overall, the gorgeous display makes it worth keeping for now."
    )


def create_txt_file(path: Path, content: str, *, encoding: str = "utf-8") -> Path:
    """Create a temporary text file with the specified encoding."""
    path.write_text(content, encoding=encoding)
    return path


def create_docx_file(
    path: Path,
    paragraphs: list[str],
    tables: list[list[list[str]]] | None = None,
) -> Path:
    """Create a temporary DOCX file containing paragraphs and optional tables."""
    doc = Document()
    for para in paragraphs:
        doc.add_paragraph(para)
    if tables:
        for table_data in tables:
            if not table_data:
                continue
            rows = len(table_data)
            cols = len(table_data[0])
            table = doc.add_table(rows=rows, cols=cols)
            for row_idx, row_values in enumerate(table_data):
                for col_idx, cell_text in enumerate(row_values):
                    table.cell(row_idx, col_idx).text = cell_text
    doc.save(path)
    return path


def create_pdf_file(path: Path, pages_text: list[str] | None = None) -> Path:
    """Create a temporary PDF file with selectable text pages or a single blank page."""
    writer = PdfWriter()
    if not pages_text:
        writer.add_blank_page(width=200, height=200)
    else:
        for text in pages_text:
            page = writer.add_blank_page(width=612, height=792)
            font_dict = DictionaryObject(
                {
                    NameObject("/Type"): NameObject("/Font"),
                    NameObject("/Subtype"): NameObject("/Type1"),
                    NameObject("/BaseFont"): NameObject("/Helvetica"),
                }
            )
            font_ref = writer._add_object(font_dict)
            page[NameObject("/Resources")] = DictionaryObject(
                {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font_ref})}
            )
            escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            stream = DecodedStreamObject()
            stream.set_data(f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("latin-1"))
            stream_ref = writer._add_object(stream)
            page[NameObject("/Contents")] = stream_ref

    with path.open("wb") as handle:
        writer.write(handle)
    return path
