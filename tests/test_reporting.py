"""Tests for plain-text formatters and structured JSON/CSV exporters."""

import csv
import json
from pathlib import Path

import pytest

from text_analyzer.core.analyzer import analyze_text
from text_analyzer.exceptions import ExportError
from text_analyzer.reporting.exporters import (
    CSV_HEADERS,
    export_report_to_csv,
    export_report_to_json,
    report_to_csv_rows,
    report_to_dict,
)
from text_analyzer.reporting.formatters import (
    format_full_report,
    format_least_words,
    format_letter_frequencies,
    format_sentence_stats,
    format_top_bigrams,
    format_top_words,
)


def test_formatters_empty_and_pluralization(sample_review_text: str) -> None:
    assert "No non-stop words found." in format_top_words([])
    assert "No non-stop words found." in format_least_words([])
    assert "No recurring bigrams found." in format_top_bigrams([])
    assert "No alphabetic characters found." in format_letter_frequencies([])

    report = analyze_text(sample_review_text)
    sentence_text = format_sentence_stats(report.sentences)
    assert "1 time" in sentence_text
    assert "1 times" not in sentence_text

    full = format_full_report(report)
    for expected_header in (
        "WORD SUMMARY:",
        "TOP 5 WORDS:",
        "LEAST 5 WORDS:",
        "TOP 5 BIGRAMS:",
        "LETTER FREQUENCY:",
        "SENTENCE STATS:",
        "READABILITY (ENGLISH ESTIMATE):",
        "SENTIMENT ANALYSIS:",
    ):
        assert expected_header in full


def test_json_and_csv_exports(tmp_path: Path, sample_review_text: str) -> None:
    report = analyze_text(sample_review_text)

    json_path = tmp_path / "report.json"
    csv_path = tmp_path / "report.csv"

    assert export_report_to_json(report, json_path) == json_path
    assert export_report_to_csv(report, csv_path) == csv_path

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload == report_to_dict(report)
    assert payload["words"]["total_words"] == report.words.total_words
    assert payload["readability"]["total_syllables"] == report.readability.total_syllables
    assert payload["sentiment"]["sentiment_label"] == report.sentiment.sentiment_label

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))

    assert tuple(rows[0]) == CSV_HEADERS
    assert rows[1:] == [[str(cell) for cell in r] for r in report_to_csv_rows(report)]
    sections = {row[0] for row in rows[1:]}
    assert {
        "summary",
        "readability",
        "document_sentiment",
        "top_words",
        "least_words",
        "top_bigrams",
        "letter_frequencies",
        "top_sentences",
    }.issubset(sections)


def test_exporter_error_handling(tmp_path: Path, sample_review_text: str) -> None:
    report = analyze_text(sample_review_text)
    missing_parent = tmp_path / "missing_dir" / "out.json"

    with pytest.raises(ExportError):
        export_report_to_json(report, missing_parent)
    with pytest.raises(ExportError):
        export_report_to_csv(report, missing_parent)
    with pytest.raises(ExportError):
        export_report_to_json(report, tmp_path)
    with pytest.raises(ExportError):
        report_to_dict("not a report")  # type: ignore[arg-type]
