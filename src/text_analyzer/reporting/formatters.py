"""Shared human-readable formatters for CLI and GUI output."""

from text_analyzer.models import (
    AnalysisReport,
    BigramFrequency,
    LetterFrequency,
    ReadabilityResult,
    SentenceAnalysisResult,
    SentenceSentimentSummary,
    SentimentResult,
    WordAnalysisResult,
    WordFrequency,
)


def _format_times(count: int) -> str:
    return "1 time" if count == 1 else f"{count} times"


def format_word_summary(result: WordAnalysisResult) -> str:
    """Format high-level word count and lexical diversity metrics."""
    header = "WORD SUMMARY:\n" + "-" * 25
    return (
        f"{header}\n"
        f"Total Words: {result.total_words}\n"
        f"Unique Words: {result.unique_words}\n"
        f"Lexical Diversity (TTR): {result.lexical_diversity:.2f}\n"
        f"Average Word Length: {result.average_word_length:.2f} chars"
    )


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


def format_top_bigrams(bigrams: list[BigramFrequency], *, limit: int = 5) -> str:
    """Format most frequent two-word sequences into a readable section."""
    header = f"TOP {limit} BIGRAMS:\n" + "-" * 25
    if not bigrams:
        return f"{header}\nNo recurring bigrams found."
    lines = [f"'{item.bigram}': {item.count}" for item in bigrams]
    return f"{header}\n" + "\n".join(lines)


def format_letter_frequencies(frequencies: list[LetterFrequency]) -> str:
    """Format alphabetic character frequencies into a readable section."""
    header = "LETTER FREQUENCY:\n" + "-" * 25
    if not frequencies:
        return f"{header}\nNo alphabetic characters found."
    lines = [f"{item.letter.upper()}: {item.count}" for item in frequencies]
    return f"{header}\n" + "\n".join(lines)


def format_sentence_stats(result: SentenceAnalysisResult) -> str:
    """Format sentence count, average sentence length, and recurring sentence stats."""
    header = "SENTENCE STATS:\n" + "-" * 25
    lines = [
        header,
        f"Total Sentences: {result.total_sentences}",
        f"Average Sentence Length: {result.average_sentence_length:.2f} words",
    ]
    if result.top_sentences:
        lines.append("")
        lines.append("Top Most Frequent:")
        for item in result.top_sentences:
            lines.append(f"'{item.sentence}': {_format_times(item.count)}")
    return "\n".join(lines)


def format_readability(result: ReadabilityResult) -> str:
    """Format English readability estimates."""
    header = "READABILITY (ENGLISH ESTIMATE):\n" + "-" * 25
    return (
        f"{header}\n"
        f"Flesch Reading Ease: {result.flesch_reading_ease:.2f}\n"
        f"Flesch-Kincaid Grade: {result.flesch_kincaid_grade:.2f}\n"
        f"Total Syllables: {result.total_syllables}\n"
        f"Avg Syllables / Word: {result.average_syllables_per_word:.2f}"
    )


def format_sentiment(result: SentimentResult) -> str:
    """Format lexicon-based sentiment polarity and subjectivity scores."""
    header = "SENTIMENT ANALYSIS:\n" + "-" * 25
    return (
        f"{header}\n"
        f"Sentiment: {result.sentiment_label} ({result.polarity:.2f})\n"
        f"Tone: {result.subjectivity_label} ({result.subjectivity:.2f})"
    )


def format_sentence_sentiment_summary(summary: SentenceSentimentSummary) -> str:
    """Format sentence-level sentiment summary counts and per-sentence scores."""
    header = "SENTENCE SENTIMENT BREAKDOWN:\n" + "-" * 25
    lines = [
        header,
        (
            f"Counts: Positive={summary.positive_count}, "
            f"Negative={summary.negative_count}, Neutral={summary.neutral_count}"
        ),
        f"Average Sentence Polarity: {summary.average_polarity:.2f}",
    ]
    if summary.sentences:
        lines.append("")
        for item in summary.sentences:
            lines.append(
                f"[{item.sentiment_label} | pol={item.polarity:.2f}, "
                f"subj={item.subjectivity:.2f}] {item.sentence}"
            )
    return "\n".join(lines)


def format_full_report(report: AnalysisReport) -> str:
    """Format a complete AnalysisReport as readable plain text."""
    sections = [
        format_word_summary(report.words),
        format_top_words(report.words.top_words, limit=report.word_limit),
        format_least_words(report.words.least_words, limit=report.word_limit),
        format_top_bigrams(report.words.top_bigrams, limit=report.bigram_limit),
        format_letter_frequencies(report.letters.frequencies),
        format_sentence_stats(report.sentences),
        format_readability(report.readability),
        format_sentiment(report.sentiment),
        format_sentence_sentiment_summary(report.sentence_sentiment),
    ]
    return "\n\n".join(sections)
