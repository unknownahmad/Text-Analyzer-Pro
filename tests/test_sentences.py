"""Tests for sentence splitting, sentence counts, and average sentence length."""

import pytest

from text_analyzer.core.sentences import (
    analyze_sentences,
    calculate_average_sentence_length,
    count_sentences,
    get_top_sentences,
    split_sentences,
)
from text_analyzer.exceptions import AnalysisError
from text_analyzer.models import SentenceFrequency


def test_split_sentences_handles_abbreviations_decimals_and_urls() -> None:
    text = "Dr. Smith earned $3.14 at U.S.A. Inc. Visit https://example.com!"
    sentences = split_sentences(text)
    assert sentences == [
        "Dr. Smith earned $3.14 at U.S.A. Inc.",
        "Visit https://example.com!",
    ]


def test_split_sentences_handles_latin_abbreviations_ellipses_and_paragraphs() -> None:
    text = (
        "Use tools, e.g. Python and SQL. That is, i.e. fast?!\n\n"
        "Wait... what happened?\n\n"
        "Paragraph without trailing punctuation"
    )
    sentences = split_sentences(text)
    assert sentences == [
        "Use tools, e.g. Python and SQL.",
        "That is, i.e. fast?!",
        "Wait... what happened?",
        "Paragraph without trailing punctuation",
    ]


def test_split_sentences_empty_and_invalid_input() -> None:
    assert split_sentences("") == []
    assert split_sentences("   \n\t ") == []
    assert count_sentences("") == 0
    assert calculate_average_sentence_length("") == 0.0

    with pytest.raises(AnalysisError):
        split_sentences(42)  # type: ignore[arg-type]


def test_sentence_stats_preserve_original_casing_and_compute_avg_length() -> None:
    text = "Hello world. hello world. One two three four!"
    result = analyze_sentences(text, limit=2)
    assert result.total_sentences == 3
    assert result.top_sentences == [
        SentenceFrequency("Hello world.", 2),
        SentenceFrequency("One two three four!", 1),
    ]
    assert result.average_sentence_length == pytest.approx((2 + 2 + 4) / 3)
    assert get_top_sentences(text, limit=1) == [SentenceFrequency("Hello world.", 2)]


def test_sentence_limit_validation() -> None:
    with pytest.raises(AnalysisError):
        get_top_sentences("Hello world.", limit=0)
    with pytest.raises(AnalysisError):
        analyze_sentences("Hello world.", limit=-2)
