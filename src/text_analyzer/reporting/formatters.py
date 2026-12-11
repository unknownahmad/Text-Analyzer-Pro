"""Shared human-readable formatters for CLI and GUI output."""

from text_analyzer.models import (
    AnalysisReport,
    LetterFrequency,
    SentenceAnalysisResult,
    SentimentResult,
    WordFrequency,
)


def _format_times(count: int) -> str:
    return "1 time" if count == 1 else f"{count} times"


def format_top_words(words: list[WordFrequency], *, limit: int = 5) -> str:
    """Format most frequent words into a readable section."""
    header = f"TOP {limit} WORDS:\n" + "-" * 25
    if not words:
        return f"{header}\nNo non-stop words found."
    lines = [f"'{item.word}': {item.count}" for item in words]
    return f"{header}\n" + "\n".join(lines)


def format_least_words(words: list[WordFrequency], *, limit: int = 5) -> str:
    """Format least frequent words into a readable section."""
    header = f"LEAST {limit} WORDS:\n" + "-" * 25
    if not words:
        return f"{header}\nNo non-stop words found."
    lines = [f"'{item.word}': {item.count}" for item in words]
    return f"{header}\n" + "\n".join(lines)


def format_letter_frequencies(frequencies: list[LetterFrequency]) -> str:
    """Format alphabetic character frequencies into a readable section."""
    header = "LETTER FREQUENCY:\n" + "-" * 25
    if not frequencies:
        return f"{header}\nNo alphabetic characters found."
    lines = [f"{item.letter.upper()}: {item.count}" for item in frequencies]
    return f"{header}\n" + "\n".join(lines)


def format_sentence_stats(result: SentenceAnalysisResult) -> str:
    """Format sentence count and recurring sentence stats."""
    header = "SENTENCE STATS:\n" + "-" * 25
    lines = [header, f"Total Sentences: {result.total_sentences}"]
    if result.top_sentences:
        lines.append("")
        lines.append("Top Most Frequent:")
        for item in result.top_sentences:
            lines.append(f"'{item.sentence}': {_format_times(item.count)}")
    return "\n".join(lines)


def format_sentiment(result: SentimentResult) -> str:
    """Format lexicon-based sentiment polarity and subjectivity scores."""
    header = "SENTIMENT ANALYSIS:\n" + "-" * 25
    return (
        f"{header}\n"
        f"Sentiment: {result.sentiment_label} ({result.polarity:.2f})\n"
        f"Tone: {result.subjectivity_label} ({result.subjectivity:.2f})"
    )


def format_full_report(report: AnalysisReport) -> str:
    """Format a complete AnalysisReport as readable plain text."""
    sections = [
        format_top_words(report.words.top_words, limit=report.word_limit),
        format_least_words(report.words.least_words, limit=report.word_limit),
        format_letter_frequencies(report.letters.frequencies),
        format_sentence_stats(report.sentences),
        format_sentiment(report.sentiment),
    ]
    return "\n\n".join(sections)
