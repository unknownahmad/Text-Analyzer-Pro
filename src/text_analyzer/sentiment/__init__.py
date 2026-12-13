"""Sentiment analysis subpackage."""

from text_analyzer.sentiment.analyzer import (
    analyze_sentiment,
    analyze_sentence_sentiments,
    classify_polarity,
    classify_subjectivity,
)

__all__ = [
    "analyze_sentiment",
    "analyze_sentence_sentiments",
    "classify_polarity",
    "classify_subjectivity",
]
