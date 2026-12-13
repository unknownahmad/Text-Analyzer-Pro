"""Tests for word tokenization, lexical metrics, bigrams, and letter frequencies."""

import pytest

from text_analyzer.core.words import (
    analyze_letters,
    analyze_words,
    filter_stop_words,
    get_least_words,
    get_letter_frequencies,
    get_top_bigrams,
    get_top_words,
    tokenize_words,
)
from text_analyzer.exceptions import AnalysisError
from text_analyzer.models import BigramFrequency, LetterFrequency, WordFrequency


def test_tokenize_words_preserves_contractions_and_unicode() -> None:
    text = "Don't stop! It’s café résumé time; can't ignore 2026, 123_abc, or snake_case."
    tokens = tokenize_words(text)
    assert tokens == [
        "don't",
        "stop",
        "it's",
        "café",
        "résumé",
        "time",
        "can't",
        "ignore",
        "or",
    ]


def test_tokenize_words_rejects_non_string() -> None:
    with pytest.raises(AnalysisError):
        tokenize_words(123)  # type: ignore[arg-type]


def test_filter_stop_words_removes_common_words() -> None:
    tokens = ["the", "data", "and", "python", "is", "great"]
    assert filter_stop_words(tokens) == ["data", "python", "great"]


def test_top_and_least_words_deterministic_tie_breaking() -> None:
    text = "zebra apple mango banana apple zebra"
    assert get_top_words(text, limit=3) == [
        WordFrequency("apple", 2),
        WordFrequency("zebra", 2),
        WordFrequency("banana", 1),
    ]
    assert get_least_words(text, limit=2) == [
        WordFrequency("banana", 1),
        WordFrequency("mango", 1),
    ]


@pytest.mark.parametrize("bad_limit", [0, -1, True, "5"])
def test_word_limit_validation(bad_limit: object) -> None:
    with pytest.raises(AnalysisError):
        get_top_words("hello world", limit=bad_limit)  # type: ignore[arg-type]
    with pytest.raises(AnalysisError):
        get_least_words("hello world", limit=bad_limit)  # type: ignore[arg-type]
    with pytest.raises(AnalysisError):
        get_top_bigrams("hello world", limit=bad_limit)  # type: ignore[arg-type]


def test_analyze_words_lexical_metrics_and_stopword_only() -> None:
    text = "Alpha beta alpha gamma."
    result = analyze_words(text, limit=2, bigram_limit=2)
    assert result.total_words == 4
    assert result.unique_words == 3
    assert result.lexical_diversity == pytest.approx(0.75)
    assert result.average_word_length == pytest.approx((5 + 4 + 5 + 5) / 4)

    stopword_only = analyze_words("The and is of to a in it.")
    assert stopword_only.total_words == 8
    assert stopword_only.unique_words == 8
    assert stopword_only.lexical_diversity == pytest.approx(1.0)
    assert stopword_only.top_words == []
    assert stopword_only.least_words == []
    assert stopword_only.top_bigrams == []


def test_analyze_words_empty_input_avoids_division_by_zero() -> None:
    result = analyze_words("   ")
    assert result.total_words == 0
    assert result.unique_words == 0
    assert result.lexical_diversity == 0.0
    assert result.average_word_length == 0.0
    assert result.top_words == []
    assert result.least_words == []
    assert result.top_bigrams == []


def test_bigrams_respect_sentence_and_paragraph_boundaries() -> None:
    cross_sentence = "The service was terrible. Furthermore, the staff were rude."
    assert get_top_bigrams(cross_sentence, limit=10) == []
    all_bigrams = [
        b.bigram for b in get_top_bigrams(cross_sentence, limit=10, exclude_stopwords=False)
    ]
    assert "terrible furthermore" not in all_bigrams
    assert "the service" in all_bigrams

    cross_paragraph = "Data science\n\nMachine learning"
    assert get_top_bigrams(cross_paragraph, limit=10) == [
        BigramFrequency("data science", 1),
        BigramFrequency("machine learning", 1),
    ]


def test_bigrams_stopword_non_bridging_and_repetition() -> None:
    text = "The cat and the dog chased the mouse. Data science drives data science!"
    assert get_top_bigrams("The cat and the dog chased the mouse.", limit=10) == [
        BigramFrequency("dog chased", 1),
    ]
    assert get_top_bigrams(text, limit=1) == [BigramFrequency("data science", 2)]
    assert get_top_bigrams("One. Two!") == []
    assert get_top_bigrams("") == []


def test_letter_frequencies_and_empty_input() -> None:
    assert get_letter_frequencies("bBa! 123") == [
        LetterFrequency("a", 1),
        LetterFrequency("b", 2),
    ]
    assert analyze_letters("").frequencies == []
    with pytest.raises(AnalysisError):
        get_letter_frequencies(None)  # type: ignore[arg-type]
