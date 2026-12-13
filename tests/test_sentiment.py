"""Tests for lexicon-based document sentiment analysis and thresholds."""

import pytest

from text_analyzer.exceptions import AnalysisError, EmptyDocumentError
from text_analyzer.sentiment.analyzer import (
    analyze_sentiment,
    classify_polarity,
    classify_subjectivity,
)


@pytest.mark.parametrize(
    ("polarity", "expected"),
    [
        (0.5, "Positive"),
        (0.1001, "Positive"),
        (0.1, "Neutral"),
        (0.0, "Neutral"),
        (-0.1, "Neutral"),
        (-0.1001, "Negative"),
        (-0.8, "Negative"),
    ],
)
def test_classify_polarity_thresholds(polarity: float, expected: str) -> None:
    assert classify_polarity(polarity) == expected


@pytest.mark.parametrize(
    ("subjectivity", "expected"),
    [
        (0.0, "Objective (Fact-based)"),
        (0.4999, "Objective (Fact-based)"),
        (0.5, "Subjective (Opinion-based)"),
        (0.95, "Subjective (Opinion-based)"),
    ],
)
def test_classify_subjectivity_thresholds(subjectivity: float, expected: str) -> None:
    assert classify_subjectivity(subjectivity) == expected


def test_analyze_sentiment_classifications() -> None:
    pos = analyze_sentiment("This library is wonderful, brilliant, and amazing!")
    assert pos.sentiment_label == "Positive"
    assert pos.polarity > 0.1

    neg = analyze_sentiment("This experience was terrible, awful, and disappointing.")
    assert neg.sentiment_label == "Negative"
    assert neg.polarity < -0.1

    neu = analyze_sentiment("The package arrived on Tuesday at three o'clock.")
    assert neu.sentiment_label == "Neutral"
    assert -0.1 <= neu.polarity <= 0.1


def test_analyze_sentiment_error_handling() -> None:
    with pytest.raises(EmptyDocumentError):
        analyze_sentiment("   ")
    with pytest.raises(AnalysisError):
        analyze_sentiment(123)  # type: ignore[arg-type]
