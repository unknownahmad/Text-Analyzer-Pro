"""Tests for English-focused syllable estimation and readability scores."""

import pytest

from text_analyzer.core.readability import analyze_readability, count_syllables
from text_analyzer.exceptions import AnalysisError


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("", 0),
        ("12345", 0),
        ("cat", 1),
        ("the", 1),
        ("make", 1),
        ("scale", 1),
        ("table", 2),
        ("simple", 2),
        ("beautiful", 3),
        ("rhythm", 1),
        ("don't", 1),
    ],
)
def test_count_syllables_heuristics(word: str, expected: int) -> None:
    assert count_syllables(word) == expected


def test_readability_exact_flesch_formulas() -> None:
    text = "The cat sat. Dogs run fast."
    result = analyze_readability(text)
    expected_ease = 206.835 - (1.015 * 3.0) - (84.6 * 1.0)
    expected_grade = (0.39 * 3.0) + (11.8 * 1.0) - 15.59

    assert result.total_syllables == 6
    assert result.average_syllables_per_word == pytest.approx(1.0)
    assert result.flesch_reading_ease == pytest.approx(expected_ease)
    assert result.flesch_kincaid_grade == pytest.approx(expected_grade)


def test_readability_ranks_simple_prose_easier_than_complex_prose() -> None:
    easy = analyze_readability("The cat sat on the mat. The dog ran fast.")
    hard = analyze_readability(
        "Electroencephalographically sophisticated multidimensional optimization "
        "methodologies necessitate extraordinary computational infrastructure."
    )
    assert easy.flesch_reading_ease > hard.flesch_reading_ease
    assert easy.flesch_kincaid_grade < hard.flesch_kincaid_grade


def test_readability_empty_and_punctuation_only_safe() -> None:
    for text in ("", "   ", "... ! ? 12345"):
        result = analyze_readability(text)
        assert result.flesch_reading_ease == 0.0
        assert result.flesch_kincaid_grade == 0.0
        assert result.total_syllables == 0
        assert result.average_syllables_per_word == 0.0


def test_readability_rejects_non_string() -> None:
    with pytest.raises(AnalysisError):
        analyze_readability(None)  # type: ignore[arg-type]
    with pytest.raises(AnalysisError):
        count_syllables(123)  # type: ignore[arg-type]
