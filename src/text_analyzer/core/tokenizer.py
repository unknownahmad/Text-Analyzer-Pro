"""Shared word tokenization utility for core analysis modules."""

import re

from text_analyzer.exceptions import AnalysisError

# Match alphabetic/Unicode word tokens, preserving internal apostrophes for contractions
# while excluding standalone numbers and underscore-joined identifiers.
_WORD_PATTERN = re.compile(r"(?<!\w)[^\W\d_]+(?:'[^\W\d_]+)*(?!\w)")


def tokenize_words(text: str) -> list[str]:
    """Normalize apostrophes and extract lowercase word tokens from text."""
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    normalized = text.replace("\u2018", "'").replace("\u2019", "'").lower()
    return _WORD_PATTERN.findall(normalized)
