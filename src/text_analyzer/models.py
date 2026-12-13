"""Typed data models for structured text analysis results."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class WordFrequency:
    """Frequency count for a single token."""

    word: str
    count: int


@dataclass(frozen=True)
class BigramFrequency:
    """Frequency count for a two-word sequence."""

    bigram: str
    count: int


@dataclass(frozen=True)
class WordAnalysisResult:
    """Word counts, lexical diversity, frequency lists, and bigrams."""

    top_words: list[WordFrequency]
    least_words: list[WordFrequency]
    total_words: int = 0
    unique_words: int = 0
    lexical_diversity: float = 0.0
    average_word_length: float = 0.0
    top_bigrams: list[BigramFrequency] = field(default_factory=list)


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
    """Sentence count, average length, and recurring sentence frequencies."""

    total_sentences: int
    top_sentences: list[SentenceFrequency]
    average_sentence_length: float = 0.0


@dataclass(frozen=True)
class ReadabilityResult:
    """English-focused readability estimates using Flesch formulas."""

    flesch_reading_ease: float
    flesch_kincaid_grade: float
    total_syllables: int
    average_syllables_per_word: float


@dataclass(frozen=True)
class SentimentResult:
    """Lexicon-based sentiment polarity and subjectivity scores."""

    polarity: float
    subjectivity: float
    sentiment_label: str
    subjectivity_label: str


@dataclass(frozen=True)
class SentenceSentiment:
    """Lexicon-based sentiment scores for a single sentence."""

    sentence: str
    polarity: float
    subjectivity: float
    sentiment_label: str


@dataclass(frozen=True)
class SentenceSentimentSummary:
    """Sentence-level sentiment breakdown and summary counts."""

    sentences: list[SentenceSentiment]
    positive_count: int
    negative_count: int
    neutral_count: int
    average_polarity: float


@dataclass(frozen=True)
class AnalysisReport:
    """Complete structured report for a text analysis run."""

    words: WordAnalysisResult
    letters: LetterAnalysisResult
    sentences: SentenceAnalysisResult
    sentiment: SentimentResult
    readability: ReadabilityResult
    sentence_sentiment: SentenceSentimentSummary
    word_limit: int = 5
    sentence_limit: int = 3
    bigram_limit: int = 5
