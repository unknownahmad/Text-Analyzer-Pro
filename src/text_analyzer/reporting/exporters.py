"""Structured JSON and CSV exporters for AnalysisReport objects."""

import csv
from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

from text_analyzer.exceptions import ExportError
from text_analyzer.models import AnalysisReport

CSV_HEADERS: tuple[str, ...] = (
    "section",
    "metric",
    "item",
    "value",
    "secondary_value",
    "label",
)


def _validate_report(report: AnalysisReport) -> None:
    if not isinstance(report, AnalysisReport):
        raise ExportError("Expected an AnalysisReport instance for export.")


def report_to_dict(report: AnalysisReport) -> dict[str, Any]:
    """Convert an AnalysisReport into a JSON-serializable dictionary."""
    _validate_report(report)
    return asdict(report)


def report_to_csv_rows(report: AnalysisReport) -> list[list[Any]]:
    """Flatten an AnalysisReport into tabular rows matching CSV_HEADERS."""
    _validate_report(report)
    rows: list[list[Any]] = [
        ["summary", "total_words", "", report.words.total_words, "", ""],
        ["summary", "unique_words", "", report.words.unique_words, "", ""],
        [
            "summary",
            "lexical_diversity",
            "",
            round(report.words.lexical_diversity, 4),
            "",
            "",
        ],
        [
            "summary",
            "average_word_length",
            "",
            round(report.words.average_word_length, 4),
            "",
            "",
        ],
        ["summary", "total_sentences", "", report.sentences.total_sentences, "", ""],
        [
            "summary",
            "average_sentence_length",
            "",
            round(report.sentences.average_sentence_length, 4),
            "",
            "",
        ],
        [
            "readability",
            "flesch_reading_ease",
            "",
            round(report.readability.flesch_reading_ease, 4),
            "",
            "",
        ],
        [
            "readability",
            "flesch_kincaid_grade",
            "",
            round(report.readability.flesch_kincaid_grade, 4),
            "",
            "",
        ],
        ["readability", "total_syllables", "", report.readability.total_syllables, "", ""],
        [
            "readability",
            "average_syllables_per_word",
            "",
            round(report.readability.average_syllables_per_word, 4),
            "",
            "",
        ],
        [
            "document_sentiment",
            "overall",
            "",
            round(report.sentiment.polarity, 4),
            round(report.sentiment.subjectivity, 4),
            f"{report.sentiment.sentiment_label} | {report.sentiment.subjectivity_label}",
        ],
        [
            "sentence_sentiment_summary",
            "positive_count",
            "",
            report.sentence_sentiment.positive_count,
            "",
            "Positive",
        ],
        [
            "sentence_sentiment_summary",
            "negative_count",
            "",
            report.sentence_sentiment.negative_count,
            "",
            "Negative",
        ],
        [
            "sentence_sentiment_summary",
            "neutral_count",
            "",
            report.sentence_sentiment.neutral_count,
            "",
            "Neutral",
        ],
        [
            "sentence_sentiment_summary",
            "average_polarity",
            "",
            round(report.sentence_sentiment.average_polarity, 4),
            "",
            "",
        ],
    ]

    for item in report.words.top_words:
        rows.append(["top_words", "count", item.word, item.count, "", ""])

    for item in report.words.least_words:
        rows.append(["least_words", "count", item.word, item.count, "", ""])

    for item in report.words.top_bigrams:
        rows.append(["top_bigrams", "count", item.bigram, item.count, "", ""])

    for item in report.letters.frequencies:
        rows.append(["letter_frequencies", "count", item.letter.upper(), item.count, "", ""])

    for item in report.sentences.top_sentences:
        rows.append(["top_sentences", "count", item.sentence, item.count, "", ""])

    for item in report.sentence_sentiment.sentences:
        rows.append(
            [
                "sentence_sentiment",
                "polarity_subjectivity",
                item.sentence,
                round(item.polarity, 4),
                round(item.subjectivity, 4),
                item.sentiment_label,
            ]
        )

    return rows


def export_report_to_json(report: AnalysisReport, output_path: str | Path) -> Path:
    """Write the complete structured AnalysisReport to a UTF-8 JSON file."""
    payload = report_to_dict(report)
    path = Path(output_path)
    try:
        with path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
    except (OSError, TypeError, ValueError) as exc:
        raise ExportError(f"Failed to export JSON report to '{path}': {exc}") from exc
    return path


def export_report_to_csv(report: AnalysisReport, output_path: str | Path) -> Path:
    """Write the structured AnalysisReport to a UTF-8 CSV file."""
    rows = report_to_csv_rows(report)
    path = Path(output_path)
    try:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(CSV_HEADERS)
            writer.writerows(rows)
    except (OSError, csv.Error) as exc:
        raise ExportError(f"Failed to export CSV report to '{path}': {exc}") from exc
    return path
