"""Matplotlib chart builders backed by structured AnalysisReport models."""

from typing import Any

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from text_analyzer.gui import theme
from text_analyzer.models import (
    LetterAnalysisResult,
    SentenceAnalysisResult,
    SentimentResult,
    WordAnalysisResult,
)


def _create_base_figure(figsize: tuple[float, float] = (6.4, 3.6)) -> tuple[Figure, Any]:
    fig = Figure(figsize=figsize, dpi=100, facecolor=theme.BG_SURFACE)
    ax = fig.add_subplot(111)
    _style_axes(ax)
    return fig, ax


def _style_axes(ax: Any) -> None:
    ax.set_facecolor(theme.BG_SURFACE)
    ax.tick_params(colors=theme.TEXT_SECONDARY, labelsize=9)
    for spine_name in ("top", "right"):
        ax.spines[spine_name].set_visible(False)
    for spine_name in ("bottom", "left"):
        ax.spines[spine_name].set_color(theme.BORDER_SUBTLE)


def _render_empty_state(ax: Any, title: str, message: str) -> None:
    ax.set_title(title, color=theme.TEXT_PRIMARY, fontsize=11, fontweight="bold", pad=10)
    ax.text(
        0.5,
        0.5,
        message,
        ha="center",
        va="center",
        color=theme.TEXT_SECONDARY,
        fontsize=10,
        transform=ax.transAxes,
    )
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def build_top_words_figure(words: WordAnalysisResult, limit: int = 5) -> Figure:
    """Build a horizontal bar chart of the most frequent non-stop words."""
    fig, ax = _create_base_figure()
    items = words.top_words[:limit]
    title = f"Top {limit} Non-Stop Words"

    if not items:
        _render_empty_state(ax, title, "No non-stop words available for charting.")
        fig.tight_layout()
        return fig

    labels = [item.word for item in reversed(items)]
    counts = [item.count for item in reversed(items)]

    bars = ax.barh(labels, counts, color=theme.ACCENT_PRIMARY, height=0.6)
    ax.set_title(title, color=theme.TEXT_PRIMARY, fontsize=11, fontweight="bold", pad=10)
    ax.set_xlabel("Occurrences", color=theme.TEXT_SECONDARY, fontsize=9)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="x", color=theme.BORDER_SUBTLE, linestyle="--", linewidth=0.6, alpha=0.5)
    ax.set_axisbelow(True)

    max_count = max(counts)
    ax.set_xlim(0, max_count * 1.18 + 0.5)
    for bar, count in zip(bars, counts, strict=True):
        ax.text(
            bar.get_width() + max_count * 0.02 + 0.05,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            va="center",
            ha="left",
            color=theme.TEXT_PRIMARY,
            fontsize=9,
        )

    fig.tight_layout()
    return fig


def build_letter_frequency_figure(letters: LetterAnalysisResult) -> Figure:
    """Build a bar chart of alphabetic character frequency distribution."""
    fig, ax = _create_base_figure(figsize=(7.0, 3.6))
    items = letters.frequencies
    title = "Letter Frequency Distribution"

    if not items:
        _render_empty_state(ax, title, "No alphabetic characters available for charting.")
        fig.tight_layout()
        return fig

    labels = [item.letter.upper() for item in items]
    counts = [item.count for item in items]

    ax.bar(labels, counts, color=theme.ACCENT_PRIMARY, width=0.68)
    ax.set_title(title, color=theme.TEXT_PRIMARY, fontsize=11, fontweight="bold", pad=10)
    ax.set_ylabel("Count", color=theme.TEXT_SECONDARY, fontsize=9)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", color=theme.BORDER_SUBTLE, linestyle="--", linewidth=0.6, alpha=0.5)
    ax.set_axisbelow(True)

    if len(labels) > 18:
        ax.tick_params(axis="x", labelsize=8)

    fig.tight_layout()
    return fig


def build_sentiment_figure(sentiment: SentimentResult) -> Figure:
    """Build a dual-axis visualization for sentiment polarity and subjectivity."""
    fig = Figure(figsize=(6.4, 3.4), dpi=100, facecolor=theme.BG_SURFACE)
    ax_pol = fig.add_subplot(211)
    ax_sub = fig.add_subplot(212)

    for ax in (ax_pol, ax_sub):
        _style_axes(ax)

    if sentiment.sentiment_label == "Positive":
        pol_color = theme.POSITIVE
    elif sentiment.sentiment_label == "Negative":
        pol_color = theme.NEGATIVE
    else:
        pol_color = theme.NEUTRAL

    ax_pol.barh(["Polarity"], [sentiment.polarity], color=pol_color, height=0.45)
    ax_pol.axvline(0.0, color=theme.TEXT_MUTED, linewidth=1.0, linestyle="--")
    ax_pol.set_xlim(-1.05, 1.05)
    ax_pol.set_title(
        f"Polarity: {sentiment.sentiment_label} ({sentiment.polarity:+.2f})",
        color=theme.TEXT_PRIMARY,
        fontsize=10,
        fontweight="bold",
        loc="left",
    )
    ax_pol.set_xlabel(
        "Scale: -1.0 (Negative) to +1.0 (Positive)",
        color=theme.TEXT_MUTED,
        fontsize=8,
    )

    ax_sub.barh(["Subjectivity"], [sentiment.subjectivity], color=theme.ACCENT_PRIMARY, height=0.45)
    ax_sub.axvline(0.5, color=theme.TEXT_MUTED, linewidth=1.0, linestyle="--")
    ax_sub.set_xlim(0.0, 1.05)
    ax_sub.set_title(
        f"Subjectivity: {sentiment.subjectivity_label} ({sentiment.subjectivity:.2f})",
        color=theme.TEXT_PRIMARY,
        fontsize=10,
        fontweight="bold",
        loc="left",
    )
    ax_sub.set_xlabel(
        "Scale: 0.0 (Objective) to 1.0 (Subjective)",
        color=theme.TEXT_MUTED,
        fontsize=8,
    )

    fig.tight_layout(pad=1.4)
    return fig


def _truncate_label(text: str, max_length: int = 40) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_length:
        return cleaned
    return f"{cleaned[: max_length - 3]}..."


def build_sentence_frequency_figure(sentences: SentenceAnalysisResult) -> Figure:
    """Build a horizontal bar chart of recurring sentences with summary subtitle."""
    fig, ax = _create_base_figure(figsize=(6.8, 3.6))
    items = sentences.top_sentences
    title = (
        f"Top Recurring Sentences (Total: {sentences.total_sentences}, "
        f"Avg: {sentences.average_sentence_length:.1f}w)"
    )

    if not items:
        _render_empty_state(ax, title, "No sentences available for charting.")
        fig.tight_layout()
        return fig

    labels = [_truncate_label(item.sentence) for item in reversed(items)]
    counts = [item.count for item in reversed(items)]

    bars = ax.barh(labels, counts, color=theme.ACCENT_PRIMARY, height=0.55)
    ax.set_title(title, color=theme.TEXT_PRIMARY, fontsize=10, fontweight="bold", pad=10)
    ax.set_xlabel("Occurrences", color=theme.TEXT_SECONDARY, fontsize=9)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="x", color=theme.BORDER_SUBTLE, linestyle="--", linewidth=0.6, alpha=0.5)
    ax.set_axisbelow(True)

    max_count = max(counts)
    ax.set_xlim(0, max_count * 1.2 + 0.5)
    for bar, count in zip(bars, counts, strict=True):
        ax.text(
            bar.get_width() + max_count * 0.02 + 0.05,
            bar.get_y() + bar.get_height() / 2,
            str(count),
            va="center",
            ha="left",
            color=theme.TEXT_PRIMARY,
            fontsize=9,
        )

    fig.tight_layout()
    return fig
