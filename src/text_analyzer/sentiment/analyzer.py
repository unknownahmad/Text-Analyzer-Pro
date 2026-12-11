"""Lexicon-based sentiment analysis using TextBlob's PatternAnalyzer."""

from textblob import TextBlob

from text_analyzer.exceptions import AnalysisError, EmptyDocumentError
from text_analyzer.models import SentimentResult


def classify_polarity(polarity: float) -> str:
    """Classify a polarity score in [-1.0, 1.0] into a discrete label."""
    if polarity > 0.1:
        return "Positive"
    if polarity < -0.1:
        return "Negative"
    return "Neutral"


def classify_subjectivity(subjectivity: float) -> str:
    """Classify a subjectivity score in [0.0, 1.0] into Objective or Subjective."""
    if subjectivity < 0.5:
        return "Objective (Fact-based)"
    return "Subjective (Opinion-based)"


def analyze_sentiment(text: str) -> SentimentResult:
    """Analyze sentiment polarity and subjectivity using TextBlob's PatternAnalyzer.

    Note: TextBlob's default PatternAnalyzer is a lexicon/rule-based analyzer,
    not a trained machine-learning model.
    """
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    if not text.strip():
        raise EmptyDocumentError("Cannot analyze sentiment of empty text.")

    try:
        sentiment = TextBlob(text).sentiment
        polarity = float(sentiment.polarity)
        subjectivity = float(sentiment.subjectivity)
    except Exception as exc:
        raise AnalysisError(f"Sentiment analysis failed: {exc}") from exc

    return SentimentResult(
        polarity=polarity,
        subjectivity=subjectivity,
        sentiment_label=classify_polarity(polarity),
        subjectivity_label=classify_subjectivity(subjectivity),
    )
