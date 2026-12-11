"""Word tokenization, stop-word filtering, and letter frequency analysis."""

from collections import Counter
import re

from text_analyzer.core.stopwords import ENGLISH_STOP_WORDS
from text_analyzer.exceptions import AnalysisError
from text_analyzer.models import (
    LetterAnalysisResult,
    LetterFrequency,
    WordAnalysisResult,
    WordFrequency,
)

# Match alphabetic/Unicode word tokens, preserving internal apostrophes for contractions
# while excluding standalone numbers and underscore-joined identifiers.
_WORD_PATTERN = re.compile(r"(?<!\w)[^\W\d_]+(?:'[^\W\d_]+)*(?!\w)")


def _validate_limit(limit: int) -> int:
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise AnalysisError(f"limit must be a positive integer, got {limit!r}.")
    return limit


def tokenize_words(text: str) -> list[str]:
    """Normalize apostrophes and extract lowercase word tokens from text."""
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    normalized = text.replace("\u2018", "'").replace("\u2019", "'").lower()
    return _WORD_PATTERN.findall(normalized)


def filter_stop_words(
    words: list[str],
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> list[str]:
    """Remove stop words from a token list."""
    return [word for word in words if word not in stop_words]


def _count_filtered_words(
    text: str,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> Counter[str]:
    tokens = tokenize_words(text)
    filtered = filter_stop_words(tokens, stop_words=stop_words)
    return Counter(filtered)


def get_top_words(
    text: str,
    limit: int = 5,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> list[WordFrequency]:
    """Return the most frequent non-stop words with deterministic alphabetical tie-breaking."""
    valid_limit = _validate_limit(limit)
    counts = _count_filtered_words(text, stop_words=stop_words)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [WordFrequency(word=word, count=count) for word, count in ordered[:valid_limit]]


def get_least_words(
    text: str,
    limit: int = 5,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> list[WordFrequency]:
    """Return the least frequent non-stop words with deterministic alphabetical tie-breaking."""
    valid_limit = _validate_limit(limit)
    counts = _count_filtered_words(text, stop_words=stop_words)
    ordered = sorted(counts.items(), key=lambda item: (item[1], item[0]))
    return [WordFrequency(word=word, count=count) for word, count in ordered[:valid_limit]]


def get_letter_frequencies(text: str) -> list[LetterFrequency]:
    """Return alphabetically sorted counts of alphabetic characters in text."""
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    counts = Counter(char for char in text.lower() if char.isalpha())
    return [LetterFrequency(letter=letter, count=count) for letter, count in sorted(counts.items())]


def analyze_words(
    text: str,
    limit: int = 5,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> WordAnalysisResult:
    """Compute top and least frequent non-stop words in a single pass."""
    valid_limit = _validate_limit(limit)
    counts = _count_filtered_words(text, stop_words=stop_words)
    top_ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    least_ordered = sorted(counts.items(), key=lambda item: (item[1], item[0]))
    return WordAnalysisResult(
        top_words=[WordFrequency(word=w, count=c) for w, c in top_ordered[:valid_limit]],
        least_words=[WordFrequency(word=w, count=c) for w, c in least_ordered[:valid_limit]],
    )


def analyze_letters(text: str) -> LetterAnalysisResult:
    """Compute sorted alphabetic character frequencies."""
    return LetterAnalysisResult(frequencies=get_letter_frequencies(text))
