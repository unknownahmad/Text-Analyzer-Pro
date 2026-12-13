"""Core NLP analysis subpackage."""

from text_analyzer.core.analyzer import analyze_text
from text_analyzer.core.readability import analyze_readability, count_syllables
from text_analyzer.core.sentences import (
    analyze_sentences,
    calculate_average_sentence_length,
    count_sentences,
    get_top_sentences,
    split_sentences,
)
from text_analyzer.core.stopwords import ENGLISH_STOP_WORDS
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

__all__ = [
    "ENGLISH_STOP_WORDS",
    "analyze_letters",
    "analyze_readability",
    "analyze_sentences",
    "analyze_text",
    "analyze_words",
    "calculate_average_sentence_length",
    "count_sentences",
    "count_syllables",
    "filter_stop_words",
    "get_least_words",
    "get_letter_frequencies",
    "get_top_bigrams",
    "get_top_sentences",
    "get_top_words",
    "split_sentences",
    "tokenize_words",
]
