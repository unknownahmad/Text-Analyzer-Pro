"""CustomTkinter desktop GUI for Text Analyzer Pro."""

from pathlib import Path

import customtkinter as ctk
from customtkinter import filedialog

from text_analyzer.core.sentences import analyze_sentences
from text_analyzer.core.words import get_least_words, get_letter_frequencies, get_top_words
from text_analyzer.exceptions import DocumentReadError, TextAnalyzerError
from text_analyzer.extraction.loader import load_document
from text_analyzer.reporting.formatters import (
    format_least_words,
    format_letter_frequencies,
    format_sentence_stats,
    format_sentiment,
    format_top_words,
)
from text_analyzer.sentiment.analyzer import analyze_sentiment


class TextAnalyzerApp(ctk.CTk):
    """Main desktop application window for Text Analyzer Pro."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Text Analyzer Pro")
        self.geometry("900x750")
        self._build_widgets()

    def _build_widgets(self) -> None:
        title_label = ctk.CTkLabel(
            self,
            text="📊 Text Analyzer Pro",
            font=("Helvetica", 28, "bold"),
        )
        title_label.pack(pady=(20, 10))

        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(pady=5, padx=30, fill="x")

        input_header = ctk.CTkFrame(input_frame, fg_color="transparent")
        input_header.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(
            input_header,
            text="1. Paste Text or Upload File",
            font=("Helvetica", 16, "bold"),
        ).pack(side="left")
        ctk.CTkButton(
            input_header,
            text="📂 Upload PDF / Word",
            command=self.upload_file,
            fg_color="#4a4a4a",
            hover_color="#3a3a3a",
            width=140,
        ).pack(side="right")

        self.text_input = ctk.CTkTextbox(
            input_frame,
            height=150,
            font=("Helvetica", 14),
            border_width=2,
            border_color="#3a3a3a",
            corner_radius=10,
        )
        self.text_input.pack(fill="x")

        button_label = ctk.CTkLabel(
            self,
            text="2. Select Analysis",
            font=("Helvetica", 16, "bold"),
        )
        button_label.pack(pady=(15, 0))

        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(pady=10)

        btn_style = {
            "width": 160,
            "height": 40,
            "font": ("Helvetica", 14, "bold"),
            "corner_radius": 8,
        }

        ctk.CTkButton(
            button_frame,
            text="Top 5 Words",
            command=self.run_top_words,
            **btn_style,
        ).grid(row=0, column=0, padx=10, pady=10)
        ctk.CTkButton(
            button_frame,
            text="Least 5 Words",
            command=self.run_least_words,
            **btn_style,
        ).grid(row=0, column=1, padx=10, pady=10)
        ctk.CTkButton(
            button_frame,
            text="Letter Frequency",
            command=self.run_letter_counts,
            **btn_style,
        ).grid(row=0, column=2, padx=10, pady=10)
        ctk.CTkButton(
            button_frame,
            text="Sentence Stats",
            command=self.run_sentence_stats,
            **btn_style,
        ).grid(row=1, column=0, padx=10, pady=10)
        ctk.CTkButton(
            button_frame,
            text="Sentiment Analysis",
            command=self.run_sentiment,
            fg_color="#2b7a4b",
            hover_color="#1e5c36",
            **btn_style,
        ).grid(row=1, column=1, columnspan=2, sticky="ew", padx=10, pady=10)

        output_frame = ctk.CTkFrame(self, fg_color="transparent")
        output_frame.pack(pady=5, padx=30, fill="x")

        ctk.CTkLabel(
            output_frame,
            text="3. Analysis Results",
            font=("Helvetica", 16, "bold"),
        ).pack(anchor="w", pady=(0, 5))

        self.result_box = ctk.CTkTextbox(
            output_frame,
            height=180,
            font=("Helvetica", 15),
            state="disabled",
            fg_color="#1e1e1e",
            border_width=2,
            border_color="#3a3a3a",
            corner_radius=10,
        )
        self.result_box.pack(fill="x")

    def get_user_text(self) -> str | None:
        """Read input text or show an error message if empty."""
        user_text = self.text_input.get("1.0", "end-1c")
        if not user_text.strip():
            self.display_result("⚠️ Error: Please paste some text first!")
            return None
        return user_text

    def display_result(self, text_to_show: str) -> None:
        """Update the read-only results box."""
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", text_to_show)
        self.result_box.configure(state="disabled")

    def upload_file(self) -> None:
        """Open a file dialog and load text from a supported document."""
        file_path = filedialog.askopenfilename(
            title="Select a Document",
            filetypes=[("Documents", "*.pdf *.docx *.txt"), ("All Files", "*.*")],
        )
        if not file_path:
            return

        try:
            content = load_document(file_path)
        except DocumentReadError as exc:
            self.display_result(f"⚠️ Error loading file: {exc}")
            return

        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", content)
        self.display_result(f"✅ Successfully loaded: {Path(file_path).name}")

    def run_top_words(self) -> None:
        """Display the most frequent non-stop words."""
        text = self.get_user_text()
        if not text:
            return
        try:
            result = get_top_words(text)
        except TextAnalyzerError as exc:
            self.display_result(f"⚠️ Error: {exc}")
            return
        self.display_result(f"🏆 {format_top_words(result)}")

    def run_least_words(self) -> None:
        """Display the least frequent non-stop words."""
        text = self.get_user_text()
        if not text:
            return
        try:
            result = get_least_words(text)
        except TextAnalyzerError as exc:
            self.display_result(f"⚠️ Error: {exc}")
            return
        self.display_result(f"📉 {format_least_words(result)}")

    def run_letter_counts(self) -> None:
        """Display alphabetic character frequencies."""
        text = self.get_user_text()
        if not text:
            return
        try:
            result = get_letter_frequencies(text)
        except TextAnalyzerError as exc:
            self.display_result(f"⚠️ Error: {exc}")
            return
        self.display_result(f"🔤 {format_letter_frequencies(result)}")

    def run_sentence_stats(self) -> None:
        """Display sentence count and recurring sentences."""
        text = self.get_user_text()
        if not text:
            return
        try:
            result = analyze_sentences(text)
        except TextAnalyzerError as exc:
            self.display_result(f"⚠️ Error: {exc}")
            return
        self.display_result(f"📝 {format_sentence_stats(result)}")

    def run_sentiment(self) -> None:
        """Display lexicon-based sentiment polarity and subjectivity."""
        text = self.get_user_text()
        if not text:
            return
        try:
            result = analyze_sentiment(text)
        except TextAnalyzerError as exc:
            self.display_result(f"⚠️ Error: {exc}")
            return
        self.display_result(f"🎭 {format_sentiment(result)}")


def main() -> None:
    """Configure CustomTkinter appearance and launch the GUI."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = TextAnalyzerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
