"""Headless tests for GUI import safety, chart builders, and background worker."""

import importlib.util
import threading
import time
import tkinter as tk
from pathlib import Path

from matplotlib.figure import Figure

from text_analyzer.core.analyzer import analyze_text
from text_analyzer.gui.charts import (
    build_letter_frequency_figure,
    build_sentence_frequency_figure,
    build_sentiment_figure,
    build_top_words_figure,
)
from text_analyzer.gui.worker import BackgroundTaskRunner
from text_analyzer.models import (
    LetterAnalysisResult,
    SentenceAnalysisResult,
    SentimentResult,
    WordAnalysisResult,
)


def test_gui_modules_import_safely_without_window() -> None:
    import text_analyzer.gui  # noqa: F401
    import text_analyzer.gui.app  # noqa: F401
    import text_analyzer.gui.charts  # noqa: F401
    import text_analyzer.gui.panels  # noqa: F401
    import text_analyzer.gui.theme  # noqa: F401
    import text_analyzer.gui.worker  # noqa: F401

    spec = importlib.util.spec_from_file_location("root_gui_check", Path("gui.py"))
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    assert tk._default_root is None


def test_charts_render_real_report_data(sample_review_text: str) -> None:
    report = analyze_text(sample_review_text, word_limit=4)

    words_fig = build_top_words_figure(report.words, limit=4)
    letters_fig = build_letter_frequency_figure(report.letters)
    sentiment_fig = build_sentiment_figure(report.sentiment)
    sentences_fig = build_sentence_frequency_figure(report.sentences)

    for fig in (words_fig, letters_fig, sentiment_fig, sentences_fig):
        assert isinstance(fig, Figure)
        assert len(fig.axes) >= 1

    assert len(sentiment_fig.axes) == 2
    assert len(words_fig.axes[0].patches) == len(report.words.top_words[:4])
    assert len(letters_fig.axes[0].patches) == len(report.letters.frequencies)
    assert len(sentences_fig.axes[0].patches) == len(report.sentences.top_sentences)


def test_charts_handle_empty_datasets_safely() -> None:
    empty_words = WordAnalysisResult(top_words=[], least_words=[])
    empty_letters = LetterAnalysisResult(frequencies=[])
    empty_sentences = SentenceAnalysisResult(total_sentences=0, top_sentences=[])
    neutral_sentiment = SentimentResult(0.0, 0.0, "Neutral", "Objective (Fact-based)")

    for fig in (
        build_top_words_figure(empty_words, limit=5),
        build_letter_frequency_figure(empty_letters),
        build_sentence_frequency_figure(empty_sentences),
        build_sentiment_figure(neutral_sentiment),
    ):
        assert isinstance(fig, Figure)
        assert len(fig.axes) >= 1


def test_background_worker_runs_off_main_thread_and_prevents_overlap() -> None:
    runner = BackgroundTaskRunner()
    main_tid = threading.get_ident()
    worker_tids: list[int] = []
    started = threading.Event()
    release = threading.Event()

    def slow_task() -> str:
        worker_tids.append(threading.get_ident())
        started.set()
        release.wait(timeout=2.0)
        return "done"

    assert runner.submit("slow", slow_task) is True
    assert started.wait(timeout=1.0)
    assert runner.is_busy is True
    assert runner.submit("overlap", lambda: "ignored") is False

    release.set()
    result = None
    for _ in range(40):
        result = runner.poll()
        if result is not None:
            break
        time.sleep(0.02)

    assert result is not None
    assert result.task_name == "slow"
    assert result.payload == "done"
    assert result.error is None
    assert runner.is_busy is False
    assert worker_tids and worker_tids[0] != main_tid


def test_background_worker_captures_errors_and_handles_stop() -> None:
    runner = BackgroundTaskRunner()

    def failing_task() -> None:
        raise ValueError("boom")

    assert runner.submit("fail", failing_task) is True
    result = None
    for _ in range(40):
        result = runner.poll()
        if result is not None:
            break
        time.sleep(0.02)

    assert result is not None
    assert isinstance(result.error, ValueError)
    assert runner.is_busy is False

    runner.stop()
    assert runner.submit("after_stop", lambda: 1) is False
    assert runner.poll() is None


def test_background_worker_remains_busy_until_result_is_polled() -> None:
    runner = BackgroundTaskRunner()
    finished = threading.Event()

    def quick_task() -> str:
        finished.set()
        return "ok"

    assert runner.submit("quick", quick_task) is True
    assert finished.wait(timeout=1.0)
    # Yield briefly so the worker completes its finally block before poll() is called.
    time.sleep(0.02)

    assert runner.is_busy is True
    assert runner.submit("overlap_before_poll", lambda: "skip") is False

    result = runner.poll()
    assert result is not None
    assert result.payload == "ok"
    assert runner.is_busy is False


def test_background_worker_poll_loop_never_misses_rapid_completion() -> None:
    runner = BackgroundTaskRunner()

    for idx in range(50):
        assert runner.submit(f"job-{idx}", lambda value=idx: value) is True
        received = None
        for _ in range(200):
            polled = runner.poll()
            if polled is not None:
                received = polled
                break
            # Replicates GUI _poll_worker invariant: if poll() returned None,
            # is_busy must be True so polling never stops prematurely.
            assert runner.is_busy is True
            time.sleep(0.001)

        assert received is not None
        assert received.payload == idx
        assert runner.is_busy is False
