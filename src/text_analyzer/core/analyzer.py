"""Central text analysis service coordinating all core analyzers."""

from text_analyzer.core.sentences import analyze_sentences
from text_analyzer.core.words import analyze_letters, analyze_words
from text_analyzer.exceptions import AnalysisError, EmptyDocumentError
from text_analyzer.models import AnalysisReport
from text_analyzer.sentiment.analyzer import analyze_sentiment


def analyze_text(
    text: str,
    *,
    word_limit: int = 5,
    sentence_limit: int = 3,
) -> AnalysisReport:
    """Run word, letter, sentence, and sentiment analysis on text and return a structured report."""
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    if not text.strip():
        raise EmptyDocumentError("Cannot analyze empty text.")

    words = analyze_words(text, limit=word_limit)
    letters = analyze_letters(text)
    sentences = analyze_sentences(text, limit=sentence_limit)
    sentiment = analyze_sentiment(text)

    return AnalysisReport(
        words=words,
        letters=letters,
        sentences=sentences,
        sentiment=sentiment,
        word_limit=word_limit,
        sentence_limit=sentence_limit,
    )
