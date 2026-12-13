"""Word tokenization, stop-word filtering, n-grams, and letter frequency analysis.

Stopword policy:
    - Summary metrics (`total_words`, `unique_words`, `lexical_diversity`, and
      `average_word_length`) include all tokenized words (stopwords included)
      so they reflect the full lexical structure of the text.
    - `get_top_words`, `get_least_words`, and `get_top_bigrams` exclude
      stopwords by default so content-bearing terms stand out.
"""

from collections import Counter

from text_analyzer.core.sentences import split_sentences
from text_analyzer.core.stopwords import ENGLISH_STOP_WORDS
from text_analyzer.core.tokenizer import tokenize_words
from text_analyzer.exceptions import AnalysisError
from text_analyzer.models import (
    BigramFrequency,
    LetterAnalysisResult,
    LetterFrequency,
    WordAnalysisResult,
    WordFrequency,
)


def _validate_limit(limit: int) -> int:
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise AnalysisError(f"limit must be a positive integer, got {limit!r}.")
    return limit


def filter_stop_words(
    words: list[str],
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> list[str]:
    """Remove stop words from a token list."""
    return [word for word in words if word not in stop_words]


def _count_filtered_words(
    tokens: list[str],
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> Counter[str]:
    filtered = filter_stop_words(tokens, stop_words=stop_words)
    return Counter(filtered)


def _count_bigrams(
    sentences: list[str],
    *,
    exclude_stopwords: bool = True,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> Counter[str]:
    """Count consecutive two-word sequences within individual sentences."""
    counts: Counter[str] = Counter()
    for sentence in sentences:
        sentence_tokens = tokenize_words(sentence)
        if len(sentence_tokens) < 2:
            continue
        for first, second in zip(sentence_tokens, sentence_tokens[1:], strict=False):
            if exclude_stopwords and (first in stop_words or second in stop_words):
                continue
            counts[f"{first} {second}"] += 1
    return counts


def get_top_words(
    text: str,
    limit: int = 5,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> list[WordFrequency]:
    """Return the most frequent non-stop words with deterministic alphabetical tie-breaking."""
    valid_limit = _validate_limit(limit)
    tokens = tokenize_words(text)
    counts = _count_filtered_words(tokens, stop_words=stop_words)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [WordFrequency(word=word, count=count) for word, count in ordered[:valid_limit]]


def get_least_words(
    text: str,
    limit: int = 5,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> list[WordFrequency]:
    """Return the least frequent non-stop words with deterministic alphabetical tie-breaking."""
    valid_limit = _validate_limit(limit)
    tokens = tokenize_words(text)
    counts = _count_filtered_words(tokens, stop_words=stop_words)
    ordered = sorted(counts.items(), key=lambda item: (item[1], item[0]))
    return [WordFrequency(word=word, count=count) for word, count in ordered[:valid_limit]]


def get_top_bigrams(
    text: str,
    limit: int = 5,
    *,
    exclude_stopwords: bool = True,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> list[BigramFrequency]:
    """Return the most frequent two-word sequences within individual sentences.

    Bigrams never cross sentence or paragraph boundaries. When `exclude_stopwords`
    is True (the default), consecutive pairs containing any stop word are omitted
    rather than bridging across removed words.
    """
    valid_limit = _validate_limit(limit)
    sentences = split_sentences(text)
    counts = _count_bigrams(
        sentences,
        exclude_stopwords=exclude_stopwords,
        stop_words=stop_words,
    )
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [BigramFrequency(bigram=bg, count=count) for bg, count in ordered[:valid_limit]]


def get_letter_frequencies(text: str) -> list[LetterFrequency]:
    """Return alphabetically sorted counts of alphabetic characters in text."""
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    counts = Counter(char for char in text.lower() if char.isalpha())
    return [LetterFrequency(letter=letter, count=count) for letter, count in sorted(counts.items())]


def analyze_words(
    text: str,
    limit: int = 5,
    *,
    bigram_limit: int = 5,
    stop_words: frozenset[str] = ENGLISH_STOP_WORDS,
) -> WordAnalysisResult:
    """Compute word summary metrics, top/least non-stop words, and sentence-scoped bigrams."""
    valid_limit = _validate_limit(limit)
    valid_bigram_limit = _validate_limit(bigram_limit)

    tokens = tokenize_words(text)
    total_words = len(tokens)
    unique_words = len(set(tokens))
    lexical_diversity = (unique_words / total_words) if total_words > 0 else 0.0
    average_word_length = (
        (sum(len(token) for token in tokens) / total_words) if total_words > 0 else 0.0
    )

    counts = _count_filtered_words(tokens, stop_words=stop_words)
    top_ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    least_ordered = sorted(counts.items(), key=lambda item: (item[1], item[0]))

    sentences = split_sentences(text)
    bigram_counts = _count_bigrams(sentences, exclude_stopwords=True, stop_words=stop_words)
    bigram_ordered = sorted(bigram_counts.items(), key=lambda item: (-item[1], item[0]))

    return WordAnalysisResult(
        top_words=[WordFrequency(word=w, count=c) for w, c in top_ordered[:valid_limit]],
        least_words=[WordFrequency(word=w, count=c) for w, c in least_ordered[:valid_limit]],
        total_words=total_words,
        unique_words=unique_words,
        lexical_diversity=lexical_diversity,
        average_word_length=average_word_length,
        top_bigrams=[
            BigramFrequency(bigram=bg, count=c) for bg, c in bigram_ordered[:valid_bigram_limit]
        ],
    )


def analyze_letters(text: str) -> LetterAnalysisResult:
    """Compute sorted alphabetic character frequencies."""
    return LetterAnalysisResult(frequencies=get_letter_frequencies(text))
