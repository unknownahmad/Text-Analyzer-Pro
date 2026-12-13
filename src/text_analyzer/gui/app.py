"""CustomTkinter desktop GUI for Text Analyzer Pro."""

from pathlib import Path

import customtkinter as ctk
from customtkinter import filedialog

from text_analyzer.core.analyzer import analyze_text
from text_analyzer.exceptions import DocumentReadError, ExportError, TextAnalyzerError
from text_analyzer.extraction.loader import load_document
from text_analyzer.gui import theme
from text_analyzer.gui.charts import (
    build_letter_frequency_figure,
    build_sentence_frequency_figure,
    build_sentiment_figure,
    build_top_words_figure,
)
from text_analyzer.gui.panels import ChartFrame, KpiCard, SectionTextBox
from text_analyzer.gui.worker import BackgroundTaskRunner, TaskResult
from text_analyzer.models import AnalysisReport
from text_analyzer.reporting.exporters import export_report_to_csv, export_report_to_json
from text_analyzer.reporting.formatters import (
    format_full_report,
    format_least_words,
    format_letter_frequencies,
    format_readability,
    format_sentence_stats,
    format_sentiment,
    format_top_bigrams,
    format_top_words,
    format_word_summary,
)

_NAV_ITEMS: tuple[tuple[str, str], ...] = (
    ("overview", "Overview"),
    ("words", "Word Analysis"),
    ("sentences", "Sentence Analysis"),
    ("readability", "Readability"),
    ("sentiment", "Sentiment"),
    ("letters", "Letter Frequency"),
)
_TOP_LIMIT_CHOICES: tuple[str, ...] = ("3", "5", "10", "15", "20")
_POLL_INTERVAL_MS = 50


class TextAnalyzerApp(ctk.CTk):
    """Main desktop application window for Text Analyzer Pro."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Text Analyzer Pro")
        self.geometry("1180x780")
        self.minsize(1020, 680)
        self.configure(fg_color=theme.BG_WINDOW)

        self._runner = BackgroundTaskRunner()
        self._poll_after_id: str | None = None
        self._current_report: AnalysisReport | None = None
        self._active_section = "overview"
        self._pending_file_name: str | None = None
        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._views: dict[str, ctk.CTkFrame] = {}

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self._build_layout()
        self._select_section("overview")

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=0, minsize=220)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_workspace()

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(
            self,
            width=220,
            fg_color=theme.BG_SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(9, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="Text Analyzer Pro",
            font=theme.FONT_BRAND,
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=18, pady=(20, 2))

        ctk.CTkLabel(
            sidebar,
            text="Local NLP & Readability",
            font=theme.FONT_SMALL,
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 18))

        ctk.CTkLabel(
            sidebar,
            text="SECTIONS",
            font=theme.FONT_KPI_LABEL,
            text_color=theme.TEXT_MUTED,
            anchor="w",
        ).grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 6))

        for offset, (key, label) in enumerate(_NAV_ITEMS):
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                anchor="w",
                height=36,
                corner_radius=8,
                font=theme.FONT_BODY,
                fg_color="transparent",
                hover_color=theme.BG_SURFACE,
                text_color=theme.TEXT_PRIMARY,
                command=lambda target=key: self._select_section(target),
            )
            btn.grid(row=3 + offset, column=0, sticky="ew", padx=12, pady=2)
            self._nav_buttons[key] = btn

        settings_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        settings_frame.grid(row=10, column=0, sticky="sew", padx=14, pady=(12, 18))
        settings_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            settings_frame,
            text="TOP-N RESULTS",
            font=theme.FONT_KPI_LABEL,
            text_color=theme.TEXT_MUTED,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 4))

        self.top_limit_var = ctk.StringVar(value="5")
        self.top_limit_menu = ctk.CTkOptionMenu(
            settings_frame,
            values=list(_TOP_LIMIT_CHOICES),
            variable=self.top_limit_var,
            fg_color=theme.BG_SURFACE,
            button_color=theme.BTN_SECONDARY,
            button_hover_color=theme.BTN_SECONDARY_HOVER,
            text_color=theme.TEXT_PRIMARY,
            height=32,
        )
        self.top_limit_menu.grid(row=1, column=0, sticky="ew", pady=(0, 14))

        ctk.CTkLabel(
            settings_frame,
            text="OUTPUT ACTIONS",
            font=theme.FONT_KPI_LABEL,
            text_color=theme.TEXT_MUTED,
            anchor="w",
        ).grid(row=2, column=0, sticky="ew", padx=4, pady=(0, 6))

        self.copy_btn = ctk.CTkButton(
            settings_frame,
            text="Copy Results",
            height=34,
            corner_radius=8,
            fg_color=theme.BTN_SECONDARY,
            hover_color=theme.BTN_SECONDARY_HOVER,
            font=theme.FONT_BODY,
            command=self.copy_results,
        )
        self.copy_btn.grid(row=3, column=0, sticky="ew", pady=3)

        self.export_json_btn = ctk.CTkButton(
            settings_frame,
            text="Export JSON",
            height=34,
            corner_radius=8,
            fg_color=theme.BTN_SECONDARY,
            hover_color=theme.BTN_SECONDARY_HOVER,
            font=theme.FONT_BODY,
            command=self.export_json,
        )
        self.export_json_btn.grid(row=4, column=0, sticky="ew", pady=3)

        self.export_csv_btn = ctk.CTkButton(
            settings_frame,
            text="Export CSV",
            height=34,
            corner_radius=8,
            fg_color=theme.BTN_SECONDARY,
            hover_color=theme.BTN_SECONDARY_HOVER,
            font=theme.FONT_BODY,
            command=self.export_csv,
        )
        self.export_csv_btn.grid(row=5, column=0, sticky="ew", pady=3)

    def _build_workspace(self) -> None:
        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.grid(row=0, column=1, sticky="nsew", padx=20, pady=16)
        workspace.grid_columnconfigure(0, weight=1)
        workspace.grid_rowconfigure(2, weight=1)

        self._build_status_bar(workspace)
        self._build_input_panel(workspace)
        self._build_results_container(workspace)

    def _build_status_bar(self, parent: ctk.CTkFrame) -> None:
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        header.grid_columnconfigure(0, weight=1)

        self.section_heading = ctk.CTkLabel(
            header,
            text="Overview",
            font=theme.FONT_SECTION_TITLE,
            text_color=theme.TEXT_PRIMARY,
            anchor="w",
        )
        self.section_heading.grid(row=0, column=0, sticky="w")

        self.status_banner = ctk.CTkLabel(
            header,
            text="Ready — open a file or paste text to analyze.",
            font=theme.FONT_SMALL,
            fg_color=theme.BG_SURFACE,
            text_color=theme.TEXT_SECONDARY,
            corner_radius=8,
            padx=12,
            pady=6,
        )
        self.status_banner.grid(row=0, column=1, sticky="e")

    def _build_input_panel(self, parent: ctk.CTkFrame) -> None:
        panel = ctk.CTkFrame(
            parent,
            fg_color=theme.BG_SURFACE,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=10,
        )
        panel.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        panel.grid_columnconfigure(0, weight=1)

        toolbar = ctk.CTkFrame(panel, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 6))
        toolbar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            toolbar,
            text="Document / Text Input",
            font=theme.FONT_SUBHEADER,
            text_color=theme.TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        self.source_label = ctk.CTkLabel(
            toolbar,
            text="Source: Manual input",
            font=theme.FONT_SMALL,
            text_color=theme.TEXT_SECONDARY,
            anchor="w",
        )
        self.source_label.grid(row=0, column=1, sticky="w", padx=(14, 10))

        self.open_btn = ctk.CTkButton(
            toolbar,
            text="Open File",
            width=105,
            height=32,
            corner_radius=8,
            fg_color=theme.BTN_SECONDARY,
            hover_color=theme.BTN_SECONDARY_HOVER,
            font=theme.FONT_BODY,
            command=self.upload_file,
        )
        self.open_btn.grid(row=0, column=2, padx=(0, 8))

        self.clear_btn = ctk.CTkButton(
            toolbar,
            text="Clear",
            width=80,
            height=32,
            corner_radius=8,
            fg_color=theme.BTN_SECONDARY,
            hover_color=theme.BTN_SECONDARY_HOVER,
            font=theme.FONT_BODY,
            command=self.clear_all,
        )
        self.clear_btn.grid(row=0, column=3, padx=(0, 8))

        self.analyze_btn = ctk.CTkButton(
            toolbar,
            text="Analyze Text",
            width=120,
            height=32,
            corner_radius=8,
            fg_color=theme.ACCENT_PRIMARY,
            hover_color=theme.ACCENT_HOVER,
            font=theme.FONT_SUBHEADER,
            command=self.run_analysis,
        )
        self.analyze_btn.grid(row=0, column=4)

        self.text_input = ctk.CTkTextbox(
            panel,
            height=130,
            font=theme.FONT_BODY,
            fg_color=theme.BG_INPUT,
            text_color=theme.TEXT_PRIMARY,
            border_width=1,
            border_color=theme.BORDER_SUBTLE,
            corner_radius=8,
            wrap="word",
        )
        self.text_input.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 12))

    def _build_results_container(self, parent: ctk.CTkFrame) -> None:
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.grid(row=2, column=0, sticky="nsew")
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self._build_overview_view(container)
        self._build_words_view(container)
        self._build_sentences_view(container)
        self._build_readability_view(container)
        self._build_sentiment_view(container)
        self._build_letters_view(container)

    def _build_overview_view(self, container: ctk.CTkFrame) -> None:
        view = ctk.CTkFrame(container, fg_color="transparent")
        view.grid(row=0, column=0, sticky="nsew")
        view.grid_columnconfigure((0, 1, 2), weight=1)
        view.grid_rowconfigure(2, weight=1)

        self.kpi_total_words = KpiCard(view, "Total Words")
        self.kpi_total_words.grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=(0, 8))

        self.kpi_unique_words = KpiCard(view, "Unique Words")
        self.kpi_unique_words.grid(row=0, column=1, sticky="ew", padx=4, pady=(0, 8))

        self.kpi_lexical_div = KpiCard(view, "Lexical Diversity")
        self.kpi_lexical_div.grid(row=0, column=2, sticky="ew", padx=(8, 0), pady=(0, 8))

        self.kpi_total_sentences = KpiCard(view, "Total Sentences")
        self.kpi_total_sentences.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=(0, 10))

        self.kpi_avg_sentence_len = KpiCard(view, "Avg Sentence Length")
        self.kpi_avg_sentence_len.grid(row=1, column=1, sticky="ew", padx=4, pady=(0, 10))

        self.kpi_sentiment = KpiCard(view, "Overall Sentiment")
        self.kpi_sentiment.grid(row=1, column=2, sticky="ew", padx=(8, 0), pady=(0, 10))

        self.overview_text = SectionTextBox(view)
        self.overview_text.grid(row=2, column=0, columnspan=3, sticky="nsew")
        self.overview_text.set_text("Run an analysis to inspect the complete report summary.")
        self._views["overview"] = view

    def _build_words_view(self, container: ctk.CTkFrame) -> None:
        view = ctk.CTkFrame(container, fg_color="transparent")
        view.grid(row=0, column=0, sticky="nsew")
        view.grid_columnconfigure(0, weight=3)
        view.grid_columnconfigure(1, weight=2)
        view.grid_rowconfigure(0, weight=1)

        self.words_chart = ChartFrame(view)
        self.words_chart.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.words_text = SectionTextBox(view)
        self.words_text.grid(row=0, column=1, sticky="nsew")
        self.words_text.set_text("Word frequencies, lexical stats, and bigrams will appear here.")
        self._views["words"] = view

    def _build_sentences_view(self, container: ctk.CTkFrame) -> None:
        view = ctk.CTkFrame(container, fg_color="transparent")
        view.grid(row=0, column=0, sticky="nsew")
        view.grid_columnconfigure(0, weight=3)
        view.grid_columnconfigure(1, weight=2)
        view.grid_rowconfigure(0, weight=1)

        self.sentences_chart = ChartFrame(view)
        self.sentences_chart.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.sentences_text = SectionTextBox(view)
        self.sentences_text.grid(row=0, column=1, sticky="nsew")
        self.sentences_text.set_text("Sentence counts and recurring sentences will appear here.")
        self._views["sentences"] = view

    def _build_readability_view(self, container: ctk.CTkFrame) -> None:
        view = ctk.CTkFrame(container, fg_color="transparent")
        view.grid(row=0, column=0, sticky="nsew")
        view.grid_columnconfigure((0, 1), weight=1)
        view.grid_rowconfigure(2, weight=1)

        self.kpi_flesch_ease = KpiCard(view, "Flesch Reading Ease")
        self.kpi_flesch_ease.grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=(0, 8))

        self.kpi_flesch_grade = KpiCard(view, "Flesch-Kincaid Grade")
        self.kpi_flesch_grade.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=(0, 8))

        self.kpi_syllables = KpiCard(view, "Total Syllables")
        self.kpi_syllables.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=(0, 10))

        self.kpi_syllables_per_word = KpiCard(view, "Avg Syllables / Word")
        self.kpi_syllables_per_word.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(0, 10))

        self.readability_text = SectionTextBox(view)
        self.readability_text.grid(row=2, column=0, columnspan=2, sticky="nsew")
        self.readability_text.set_text(
            "English-focused readability estimates will appear here after analysis."
        )
        self._views["readability"] = view

    def _build_sentiment_view(self, container: ctk.CTkFrame) -> None:
        view = ctk.CTkFrame(container, fg_color="transparent")
        view.grid(row=0, column=0, sticky="nsew")
        view.grid_columnconfigure(0, weight=3)
        view.grid_columnconfigure(1, weight=2)
        view.grid_rowconfigure(0, weight=1)

        self.sentiment_chart = ChartFrame(view)
        self.sentiment_chart.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.sentiment_text = SectionTextBox(view)
        self.sentiment_text.grid(row=0, column=1, sticky="nsew")
        self.sentiment_text.set_text(
            "Document polarity and subjectivity details will appear here."
        )
        self._views["sentiment"] = view

    def _build_letters_view(self, container: ctk.CTkFrame) -> None:
        view = ctk.CTkFrame(container, fg_color="transparent")
        view.grid(row=0, column=0, sticky="nsew")
        view.grid_columnconfigure(0, weight=3)
        view.grid_columnconfigure(1, weight=2)
        view.grid_rowconfigure(0, weight=1)

        self.letters_chart = ChartFrame(view)
        self.letters_chart.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.letters_text = SectionTextBox(view)
        self.letters_text.grid(row=0, column=1, sticky="nsew")
        self.letters_text.set_text("Alphabetic character frequency counts will appear here.")
        self._views["letters"] = view

    def _select_section(self, section_key: str) -> None:
        self._active_section = section_key
        titles = dict(_NAV_ITEMS)
        self.section_heading.configure(text=titles.get(section_key, "Overview"))

        for key, btn in self._nav_buttons.items():
            if key == section_key:
                btn.configure(fg_color=theme.NAV_ACTIVE, hover_color=theme.ACCENT_HOVER)
            else:
                btn.configure(fg_color="transparent", hover_color=theme.BG_SURFACE)

        view = self._views.get(section_key)
        if view is not None:
            view.tkraise()

    def _set_status(self, message: str, level: str = "info") -> None:
        palette = {
            "info": (theme.INFO_BG, theme.INFO_TEXT),
            "success": (theme.SUCCESS_BG, theme.SUCCESS_TEXT),
            "error": (theme.ERROR_BG, theme.ERROR_TEXT),
            "neutral": (theme.BG_SURFACE, theme.TEXT_SECONDARY),
        }
        fg_color, text_color = palette.get(level, palette["neutral"])
        self.status_banner.configure(text=message, fg_color=fg_color, text_color=text_color)

    def _set_controls_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        for widget in (
            self.open_btn,
            self.clear_btn,
            self.analyze_btn,
            self.top_limit_menu,
            self.copy_btn,
            self.export_json_btn,
            self.export_csv_btn,
        ):
            widget.configure(state=state)

    def _get_top_limit(self) -> int:
        try:
            value = int(self.top_limit_var.get())
            return value if value >= 1 else 5
        except ValueError:
            return 5

    def upload_file(self) -> None:
        """Select a TXT, PDF, or DOCX document and extract its text in the background."""
        if self._runner.is_busy:
            return

        file_path = filedialog.askopenfilename(
            title="Select a Document",
            filetypes=[("Documents", "*.txt *.pdf *.docx"), ("All Files", "*.*")],
        )
        if not file_path:
            return

        path = Path(file_path)
        self._pending_file_name = path.name
        self._set_controls_enabled(False)
        self._set_status(f"Loading '{path.name}'...", level="info")

        if self._runner.submit("load_file", lambda: load_document(path)):
            self._schedule_poll()
        else:
            self._set_controls_enabled(True)

    def run_analysis(self) -> None:
        """Validate text input and start background analysis."""
        if self._runner.is_busy:
            return

        text = self.text_input.get("1.0", "end-1c")
        if not text.strip():
            self._set_status("Please paste text or open a document first.", level="error")
            return

        top_limit = self._get_top_limit()
        self._set_controls_enabled(False)
        self._set_status("Analyzing text...", level="info")

        if self._runner.submit(
            "analyze",
            lambda: analyze_text(text, word_limit=top_limit, bigram_limit=top_limit),
        ):
            self._schedule_poll()
        else:
            self._set_controls_enabled(True)

    def _schedule_poll(self) -> None:
        if self._poll_after_id is not None:
            self.after_cancel(self._poll_after_id)
        self._poll_after_id = self.after(_POLL_INTERVAL_MS, self._poll_worker)

    def _poll_worker(self) -> None:
        self._poll_after_id = None
        result = self._runner.poll()
        if result is None:
            if self._runner.is_busy:
                self._schedule_poll()
            return
        self._handle_task_result(result)

    def _handle_task_result(self, result: TaskResult) -> None:
        if result.error is not None:
            self._set_controls_enabled(True)
            if isinstance(result.error, DocumentReadError):
                self._set_status(f"File error: {result.error}", level="error")
            elif isinstance(result.error, TextAnalyzerError):
                self._set_status(f"Analysis error: {result.error}", level="error")
            else:
                self._set_status("Unexpected error during processing.", level="error")
            return

        if result.task_name == "load_file":
            content = str(result.payload)
            file_name = self._pending_file_name or "document"
            self.text_input.delete("1.0", "end")
            self.text_input.insert("1.0", content)
            self.source_label.configure(text=f"Source: {file_name}")
            self._set_controls_enabled(True)
            self._set_status(f"Loaded '{file_name}'. Running analysis...", level="info")
            self.run_analysis()
            return

        if result.task_name == "analyze":
            report: AnalysisReport = result.payload
            self._apply_report(report)
            self._set_controls_enabled(True)
            self._set_status(
                f"Analysis complete ({report.words.total_words} words, "
                f"{report.sentences.total_sentences} sentences).",
                level="success",
            )

    def _apply_report(self, report: AnalysisReport) -> None:
        self._current_report = report
        self._update_kpis(report)
        self._update_text_views(report)
        self._update_charts(report)

    def _update_kpis(self, report: AnalysisReport) -> None:
        self.kpi_total_words.set_value(f"{report.words.total_words:,}")
        self.kpi_unique_words.set_value(f"{report.words.unique_words:,}")
        self.kpi_lexical_div.set_value(
            f"{report.words.lexical_diversity:.2f}",
            subtitle="Type-Token Ratio",
        )
        self.kpi_total_sentences.set_value(f"{report.sentences.total_sentences:,}")
        self.kpi_avg_sentence_len.set_value(
            f"{report.sentences.average_sentence_length:.1f}",
            subtitle="words / sentence",
        )

        sentiment = report.sentiment
        sentiment_colors = {
            "Positive": theme.POSITIVE,
            "Negative": theme.NEGATIVE,
            "Neutral": theme.NEUTRAL,
        }
        self.kpi_sentiment.set_value(
            sentiment.sentiment_label,
            subtitle=f"Polarity {sentiment.polarity:+.2f}",
            value_color=sentiment_colors.get(sentiment.sentiment_label, theme.TEXT_PRIMARY),
        )

        readability = report.readability
        self.kpi_flesch_ease.set_value(
            f"{readability.flesch_reading_ease:.1f}",
            subtitle="Higher = easier English",
        )
        self.kpi_flesch_grade.set_value(
            f"{readability.flesch_kincaid_grade:.1f}",
            subtitle="Estimated US grade",
        )
        self.kpi_syllables.set_value(f"{readability.total_syllables:,}")
        self.kpi_syllables_per_word.set_value(f"{readability.average_syllables_per_word:.2f}")

    def _update_text_views(self, report: AnalysisReport) -> None:
        self.overview_text.set_text(format_full_report(report))

        words_sections = "\n\n".join(
            [
                format_word_summary(report.words),
                format_top_words(report.words.top_words, limit=report.word_limit),
                format_least_words(report.words.least_words, limit=report.word_limit),
                format_top_bigrams(report.words.top_bigrams, limit=report.bigram_limit),
            ]
        )
        self.words_text.set_text(words_sections)
        self.sentences_text.set_text(format_sentence_stats(report.sentences))
        self.readability_text.set_text(
            f"{format_readability(report.readability)}\n\n"
            "Note: Flesch formulas provide English-focused heuristic estimates."
        )
        self.sentiment_text.set_text(format_sentiment(report.sentiment))
        self.letters_text.set_text(format_letter_frequencies(report.letters.frequencies))

    def _update_charts(self, report: AnalysisReport) -> None:
        self.words_chart.set_figure(
            build_top_words_figure(report.words, limit=report.word_limit)
        )
        self.sentences_chart.set_figure(build_sentence_frequency_figure(report.sentences))
        self.sentiment_chart.set_figure(build_sentiment_figure(report.sentiment))
        self.letters_chart.set_figure(build_letter_frequency_figure(report.letters))

    def clear_all(self) -> None:
        """Reset input text, KPIs, charts, and report state."""
        if self._runner.is_busy:
            return

        self._current_report = None
        self._pending_file_name = None
        self.text_input.delete("1.0", "end")
        self.source_label.configure(text="Source: Manual input")

        for card in (
            self.kpi_total_words,
            self.kpi_unique_words,
            self.kpi_lexical_div,
            self.kpi_total_sentences,
            self.kpi_avg_sentence_len,
            self.kpi_sentiment,
            self.kpi_flesch_ease,
            self.kpi_flesch_grade,
            self.kpi_syllables,
            self.kpi_syllables_per_word,
        ):
            card.set_value("—", subtitle="")

        self.overview_text.set_text("Run an analysis to inspect the complete report summary.")
        self.words_text.set_text("Word frequencies, lexical stats, and bigrams will appear here.")
        self.sentences_text.set_text("Sentence counts and recurring sentences will appear here.")
        self.readability_text.set_text(
            "English-focused readability estimates will appear here after analysis."
        )
        self.sentiment_text.set_text(
            "Document polarity and subjectivity details will appear here."
        )
        self.letters_text.set_text("Alphabetic character frequency counts will appear here.")

        for chart in (
            self.words_chart,
            self.sentences_chart,
            self.sentiment_chart,
            self.letters_chart,
        ):
            chart.clear()

        self._set_status("Cleared. Ready for new text.", level="neutral")

    def copy_results(self) -> None:
        """Copy the current full formatted report to the system clipboard."""
        if self._current_report is None:
            self._set_status("Run an analysis before copying results.", level="error")
            return

        formatted = format_full_report(self._current_report)
        self.clipboard_clear()
        self.clipboard_append(formatted)
        self._set_status("Copied full analysis report to clipboard.", level="success")

    def export_json(self) -> None:
        """Export the current AnalysisReport to a JSON file."""
        if self._current_report is None:
            self._set_status("Run an analysis before exporting JSON.", level="error")
            return

        target = filedialog.asksaveasfilename(
            title="Export Analysis Report as JSON",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
        )
        if not target:
            return

        try:
            saved = export_report_to_json(self._current_report, target)
        except ExportError as exc:
            self._set_status(f"Export error: {exc}", level="error")
            return
        self._set_status(f"Exported JSON to '{saved.name}'.", level="success")

    def export_csv(self) -> None:
        """Export the current AnalysisReport to a CSV file."""
        if self._current_report is None:
            self._set_status("Run an analysis before exporting CSV.", level="error")
            return

        target = filedialog.asksaveasfilename(
            title="Export Analysis Report as CSV",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if not target:
            return

        try:
            saved = export_report_to_csv(self._current_report, target)
        except ExportError as exc:
            self._set_status(f"Export error: {exc}", level="error")
            return
        self._set_status(f"Exported CSV to '{saved.name}'.", level="success")

    def on_close(self) -> None:
        """Cancel pending polling, stop worker delivery, and close the window."""
        if self._poll_after_id is not None:
            self.after_cancel(self._poll_after_id)
            self._poll_after_id = None
        self._runner.stop()
        self.destroy()


def main() -> None:
    """Configure CustomTkinter appearance and launch the GUI."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = TextAnalyzerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
