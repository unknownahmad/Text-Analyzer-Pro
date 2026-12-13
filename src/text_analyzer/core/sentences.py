"""Heuristic sentence segmentation and sentence frequency analysis.

Limitations:
    This module uses regular-expression rules rather than a full syntactic parser.
    Uncommon abbreviations, unusual punctuation inside quotes, or capitalized words
    immediately following an ambiguous abbreviation (such as "etc.") may still
    occasionally split or merge imperfectly.
"""

from collections import Counter
import re

from text_analyzer.core.tokenizer import tokenize_words
from text_analyzer.exceptions import AnalysisError
from text_analyzer.models import SentenceAnalysisResult, SentenceFrequency

_DOT_PLACEHOLDER = "\u0000"

_URL_PATTERN = re.compile(r"https?://[^\s<>\"']+|www\.[^\s<>\"']+")
_EMAIL_PATTERN = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_DECIMAL_PATTERN = re.compile(r"(?<=\d)\.(?=\d)")
_ELLIPSIS_INTERIOR_PATTERN = re.compile(r"\.(?=\.)")
_ELLIPSIS_BEFORE_LOWER_PATTERN = re.compile(r"(?<=\.\.)\.(?=\s+[a-z])")
_INITIALISM_INTERIOR_PATTERN = re.compile(r"(?<=\b[A-Za-z])\.(?=[A-Za-z](?:\.|\b))")
_INITIALISM_BEFORE_CORP_PATTERN = re.compile(
    rf"(?<={re.escape(_DOT_PLACEHOLDER)}[A-Za-z])\.(?=\s+(?:Inc|Ltd|Corp|Co)\b)"
)
_ABBREVIATION_PATTERN = re.compile(
    r"\b("
    r"Dr|Mr|Mrs|Ms|Prof|Sr|Jr|St|Rev|Gen|Col|Lt|Sgt|Capt|"
    r"vs|Fig|No|Dept|Est|Approx|"
    r"Jan|Feb|Mar|Apr|Aug|Sept|Oct|Nov|Dec|"
    rf"e{re.escape(_DOT_PLACEHOLDER)}g|i{re.escape(_DOT_PLACEHOLDER)}e"
    r")\.",
    re.IGNORECASE,
)
_PARAGRAPH_SPLIT_PATTERN = re.compile(r"\n\s*\n+")
_SENTENCE_SPLIT_PATTERN = re.compile(r"(?<=[.!?])\s+")


def _protect_dots(match: re.Match[str]) -> str:
    return match.group(0).replace(".", _DOT_PLACEHOLDER)


def _protect_non_boundary_periods(paragraph: str) -> str:
    protected = _URL_PATTERN.sub(_protect_dots, paragraph)
    protected = _EMAIL_PATTERN.sub(_protect_dots, protected)
    protected = _DECIMAL_PATTERN.sub(_DOT_PLACEHOLDER, protected)
    protected = _ELLIPSIS_BEFORE_LOWER_PATTERN.sub(_DOT_PLACEHOLDER, protected)
    protected = _ELLIPSIS_INTERIOR_PATTERN.sub(_DOT_PLACEHOLDER, protected)
    protected = _INITIALISM_INTERIOR_PATTERN.sub(_DOT_PLACEHOLDER, protected)
    protected = _INITIALISM_BEFORE_CORP_PATTERN.sub(_DOT_PLACEHOLDER, protected)
    protected = _ABBREVIATION_PATTERN.sub(
        lambda m: m.group(0)[:-1] + _DOT_PLACEHOLDER,
        protected,
    )
    return protected


def _validate_limit(limit: int) -> int:
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise AnalysisError(f"limit must be a positive integer, got {limit!r}.")
    return limit


def _compute_top_sentences(sentences: list[str], limit: int) -> list[SentenceFrequency]:
    if not sentences:
        return []

    counts: Counter[str] = Counter()
    display_forms: dict[str, str] = {}
    for sentence in sentences:
        key = sentence.lower()
        counts[key] += 1
        if key not in display_forms:
            display_forms[key] = sentence

    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [
        SentenceFrequency(sentence=display_forms[key], count=count)
        for key, count in ordered[:limit]
    ]


def split_sentences(text: str) -> list[str]:
    """Split text into sentences while preserving original casing.

    Handles common abbreviations, decimal numbers, URLs, multiple punctuation marks,
    multiple paragraphs, and text without trailing punctuation.
    """
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")
    if not text.strip():
        return []

    sentences: list[str] = []
    for raw_paragraph in _PARAGRAPH_SPLIT_PATTERN.split(text.strip()):
        collapsed = " ".join(raw_paragraph.splitlines()).strip()
        if not collapsed:
            continue
        protected = _protect_non_boundary_periods(collapsed)
        for part in _SENTENCE_SPLIT_PATTERN.split(protected):
            restored = part.replace(_DOT_PLACEHOLDER, ".").strip()
            if restored:
                sentences.append(restored)
    return sentences


def count_sentences(text: str) -> int:
    """Count total sentences using the shared sentence splitter."""
    return len(split_sentences(text))


def calculate_average_sentence_length(text: str) -> float:
    """Return the average sentence length measured in tokenized words."""
    sentences = split_sentences(text)
    if not sentences:
        return 0.0
    total_sentence_words = sum(len(tokenize_words(sentence)) for sentence in sentences)
    return total_sentence_words / len(sentences)


def get_top_sentences(text: str, limit: int = 3) -> list[SentenceFrequency]:
    """Return the most frequently occurring sentences, preserving first-seen casing."""
    valid_limit = _validate_limit(limit)
    sentences = split_sentences(text)
    return _compute_top_sentences(sentences, valid_limit)


def analyze_sentences(text: str, limit: int = 3) -> SentenceAnalysisResult:
    """Compute sentence count, average length in words, and top recurring sentences."""
    valid_limit = _validate_limit(limit)
    sentences = split_sentences(text)
    if not sentences:
        return SentenceAnalysisResult(
            total_sentences=0,
            top_sentences=[],
            average_sentence_length=0.0,
        )

    total_sentence_words = sum(len(tokenize_words(sentence)) for sentence in sentences)
    return SentenceAnalysisResult(
        total_sentences=len(sentences),
        top_sentences=_compute_top_sentences(sentences, valid_limit),
        average_sentence_length=total_sentence_words / len(sentences),
    )
