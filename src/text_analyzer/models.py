"""Typed data models for structured text analysis results."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WordFrequency:
    """Frequency count for a single token."""

    word: str
    count: int


@dataclass(frozen=True)
class WordAnalysisResult:
    """Most and least frequent non-stop words."""

    top_words: list[WordFrequency]
    least_words: list[WordFrequency]


@dataclass(frozen=True)
class LetterFrequency:
    """Frequency count for a single alphabetic character."""

    letter: str
    count: int


@dataclass(frozen=True)
class LetterAnalysisResult:
    """Sorted character frequency counts."""

    frequencies: list[LetterFrequency]


@dataclass(frozen=True)
class SentenceFrequency:
    """Frequency count for a sentence."""

    sentence: str
    count: int


@dataclass(frozen=True)
class SentenceAnalysisResult:
    """Sentence count and recurring sentence frequencies."""

    total_sentences: int
    top_sentences: list[SentenceFrequency]


@dataclass(frozen=True)
class SentimentResult:
    """Lexicon-based sentiment polarity and subjectivity scores."""

    polarity: float
    subjectivity: float
    sentiment_label: str
    subjectivity_label: str


@dataclass(frozen=True)
class AnalysisReport:
    """Complete structured report for a text analysis run."""

    words: WordAnalysisResult
    letters: LetterAnalysisResult
    sentences: SentenceAnalysisResult
    sentiment: SentimentResult
    word_limit: int = 5
    sentence_limit: int = 3
