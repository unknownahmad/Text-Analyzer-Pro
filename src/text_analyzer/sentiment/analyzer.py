"""Lexicon-based sentiment analysis using TextBlob's PatternAnalyzer."""

from textblob import TextBlob

from text_analyzer.core.sentences import split_sentences
from text_analyzer.exceptions import AnalysisError, EmptyDocumentError
from text_analyzer.models import (
    SentimentResult,
    SentenceSentiment,
    SentenceSentimentSummary,
)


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


def analyze_sentence_sentiments(text: str) -> SentenceSentimentSummary:
    """Analyze polarity, subjectivity, and label for each sentence in text."""
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    if not text.strip():
        raise EmptyDocumentError("Cannot analyze sentiment of empty text.")

    sentences = split_sentences(text)
    if not sentences:
        return SentenceSentimentSummary(
            sentences=[],
            positive_count=0,
            negative_count=0,
            neutral_count=0,
            average_polarity=0.0,
        )

    results: list[SentenceSentiment] = []
    positive_count = 0
    negative_count = 0
    neutral_count = 0

    for sentence in sentences:
        score = analyze_sentiment(sentence)
        results.append(
            SentenceSentiment(
                sentence=sentence,
                polarity=score.polarity,
                subjectivity=score.subjectivity,
                sentiment_label=score.sentiment_label,
            )
        )
        if score.sentiment_label == "Positive":
            positive_count += 1
        elif score.sentiment_label == "Negative":
            negative_count += 1
        else:
            neutral_count += 1

    average_polarity = sum(item.polarity for item in results) / len(results)
    return SentenceSentimentSummary(
        sentences=results,
        positive_count=positive_count,
        negative_count=negative_count,
        neutral_count=neutral_count,
        average_polarity=average_polarity,
    )
