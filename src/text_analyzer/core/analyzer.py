"""Central text analysis service coordinating all core analyzers."""

from text_analyzer.core.readability import analyze_readability
from text_analyzer.core.sentences import analyze_sentences
from text_analyzer.core.words import analyze_letters, analyze_words
from text_analyzer.exceptions import AnalysisError, EmptyDocumentError
from text_analyzer.models import AnalysisReport
from text_analyzer.sentiment.analyzer import (
    analyze_sentence_sentiments,
    analyze_sentiment,
)


def analyze_text(
    text: str,
    *,
    word_limit: int = 5,
    sentence_limit: int = 3,
    bigram_limit: int = 5,
) -> AnalysisReport:
    """Run all core NLP, readability, and sentiment analyses and return a structured report."""
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    if not text.strip():
        raise EmptyDocumentError("Cannot analyze empty text.")

    words = analyze_words(text, limit=word_limit, bigram_limit=bigram_limit)
    letters = analyze_letters(text)
    sentences = analyze_sentences(text, limit=sentence_limit)
    readability = analyze_readability(text)
    sentiment = analyze_sentiment(text)
    sentence_sentiment = analyze_sentence_sentiments(text)

    return AnalysisReport(
        words=words,
        letters=letters,
        sentences=sentences,
        sentiment=sentiment,
        readability=readability,
        sentence_sentiment=sentence_sentiment,
        word_limit=word_limit,
        sentence_limit=sentence_limit,
        bigram_limit=bigram_limit,
    )
