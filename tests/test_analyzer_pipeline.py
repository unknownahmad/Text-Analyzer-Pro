"""End-to-end integration tests for the analysis pipeline and GUI import safety."""

import importlib.util
import json
import tkinter as tk
from pathlib import Path

import pytest

from conftest import create_docx_file, create_txt_file
from text_analyzer import analyze_text, load_document
from text_analyzer.exceptions import AnalysisError, EmptyDocumentError
from text_analyzer.reporting.exporters import export_report_to_csv, export_report_to_json


def test_end_to_end_txt_pipeline(tmp_path: Path, sample_review_text: str) -> None:
    src_file = create_txt_file(tmp_path / "review.txt", sample_review_text)
    loaded = load_document(src_file)
    report = analyze_text(loaded, word_limit=3, sentence_limit=2, bigram_limit=2)

    assert report.word_limit == 3
    assert report.sentence_limit == 2
    assert report.bigram_limit == 2
    assert len(report.words.top_words) == 3
    assert len(report.words.top_bigrams) == 2
    assert report.sentences.total_sentences == 4
    assert report.readability.total_syllables > 0

    json_file = tmp_path / "pipeline.json"
    csv_file = tmp_path / "pipeline.csv"
    export_report_to_json(report, json_file)
    export_report_to_csv(report, csv_file)

    assert json.loads(json_file.read_text(encoding="utf-8"))["sentences"]["total_sentences"] == 4
    assert csv_file.read_text(encoding="utf-8").startswith("section,metric,item,value")


def test_end_to_end_docx_pipeline(tmp_path: Path) -> None:
    docx_file = create_docx_file(
        tmp_path / "doc.docx",
        paragraphs=["Python analytics is clear and reliable."],
        tables=[[["Metric", "Status"], ["Coverage", "High"]]],
    )
    text = load_document(docx_file)
    report = analyze_text(text)
    assert report.words.total_words >= 8
    assert report.sentences.total_sentences == 2


def test_analyze_text_validation() -> None:
    with pytest.raises(EmptyDocumentError):
        analyze_text("   \n\t ")
    with pytest.raises(AnalysisError):
        analyze_text(123)  # type: ignore[arg-type]


def test_gui_module_import_does_not_open_window() -> None:
    import text_analyzer.gui.app  # noqa: F401

    spec = importlib.util.spec_from_file_location("root_gui", Path("gui.py"))
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    assert tk._default_root is None
