"""Command-line interface for Text Analyzer Pro."""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from text_analyzer.core.analyzer import analyze_text
from text_analyzer.exceptions import ExportError, TextAnalyzerError
from text_analyzer.extraction.loader import load_document
from text_analyzer.models import AnalysisReport
from text_analyzer.reporting.exporters import (
    export_report_to_csv,
    export_report_to_json,
    report_to_dict,
)
from text_analyzer.reporting.formatters import (
    format_full_report,
    format_least_words,
    format_letter_frequencies,
    format_readability,
    format_sentence_stats,
    format_sentiment,
    format_top_bigrams,
    format_top_words,
)


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="text-analyzer-cli",
        description="Analyze documents (.txt, .pdf, .docx) or pasted text locally.",
        epilog=(
            "Conflict rules: positional 'file' and '--text' are mutually exclusive; "
            "'--interactive' cannot be combined with 'file', '--text', '--json', or '--export'. "
            "Running with no arguments starts interactive mode."
        ),
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Path to a .txt, .pdf, or .docx document to analyze.",
    )
    parser.add_argument(
        "--text",
        help="Direct text string to analyze instead of reading a file.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Number of top/least words and bigrams to show (default: 5).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the complete analysis report as JSON to stdout.",
    )
    parser.add_argument(
        "--export",
        metavar="PATH",
        help="Save the analysis report to a .json or .csv file.",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Launch interactive multiline menu mode.",
    )
    return parser


def _parse_and_validate(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.top < 1:
        parser.error("--top must be a positive integer (>= 1).")

    if args.file is not None and args.text is not None:
        parser.error("Cannot provide both a file path and --text.")

    if args.interactive and (args.file is not None or args.text is not None):
        parser.error("--interactive cannot be combined with a file path or --text.")

    if args.interactive and (args.json or args.export is not None):
        parser.error("--interactive cannot be combined with --json or --export.")

    if (args.json or args.export is not None) and args.file is None and args.text is None:
        parser.error("--json and --export require a file path or --text.")

    return args


def _export_report(report: AnalysisReport, export_path: str, *, prefer_json: bool = False) -> Path:
    path = Path(export_path)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        return export_report_to_csv(report, path)
    if suffix == ".json" or (suffix == "" and prefer_json):
        return export_report_to_json(report, path)

    raise ExportError(
        f"Unsupported export format '{suffix or '(none)'}'. Use a .json or .csv path."
    )


def read_multiline_input() -> str | None:
    """Display the interactive banner and read multiline text until END or EOF."""
    print("=" * 60)
    print("       📊   T E X T   A N A L Y Z E R   P R O   📊")
    print("=" * 60)
    print("         Analyze words, letters, sentences, and emotion.")
    print("-" * 60)
    print("")
    print("Paste or type your text below (multiline supported).")
    print("Type END on a new line (or press Ctrl+D) to finish:")
    print("")

    lines: list[str] = []
    while True:
        try:
            prompt = ">> " if not lines else ".. "
            line = input(prompt)
        except EOFError:
            print()
            break
        if line.strip() == "END":
            break
        lines.append(line)

    text = "\n".join(lines)
    if not text.strip():
        return None
    return text


def print_menu() -> None:
    """Print the interactive analysis menu."""
    print("\n\n⚙️  ANALYSIS MENU ⚙️")
    print("-" * 32)
    print("1. Top Word Frequency")
    print("2. Letter Frequency")
    print("3. Sentence Stats")
    print("4. Sentiment Analysis (Local NLP)")
    print("5. Least Word Frequency")
    print("6. Bigrams & Readability")
    print("7. Full Report")
    print("8. Export Report (JSON / CSV)")
    print("9. Exit")


def run_interactive(top_limit: int = 5) -> int:
    """Run the interactive multiline CLI loop."""
    try:
        user_text = read_multiline_input()
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 130

    if user_text is None:
        print("Error: No text entered. Please provide valid text.", file=sys.stderr)
        return 1

    try:
        report = analyze_text(user_text, word_limit=top_limit, bigram_limit=top_limit)
    except TextAnalyzerError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    while True:
        print_menu()
        try:
            choice = input("\nSelect an option (1-9): ").strip()
        except EOFError:
            print("\nGoodbye!")
            return 0
        except KeyboardInterrupt:
            print("\nCancelled.", file=sys.stderr)
            return 130

        if choice == "1":
            print(f"\n{format_top_words(report.words.top_words, limit=report.word_limit)}")
        elif choice == "2":
            print(f"\n{format_letter_frequencies(report.letters.frequencies)}")
        elif choice == "3":
            print(f"\n{format_sentence_stats(report.sentences)}")
        elif choice == "4":
            print("\n🧠 RUNNING NLP SENTIMENT ANALYSIS...")
            print(f"\n{format_sentiment(report.sentiment)}")
        elif choice == "5":
            print(f"\n{format_least_words(report.words.least_words, limit=report.word_limit)}")
        elif choice == "6":
            print(f"\n{format_top_bigrams(report.words.top_bigrams, limit=report.bigram_limit)}")
            print(f"\n{format_readability(report.readability)}")
        elif choice == "7":
            print(f"\n{format_full_report(report)}")
        elif choice == "8":
            try:
                target = input("Enter export file path (.json or .csv): ").strip()
            except EOFError:
                print("\nGoodbye!")
                return 0
            except KeyboardInterrupt:
                print("\nCancelled.", file=sys.stderr)
                return 130
            try:
                saved = _export_report(report, target)
                print(f"Report exported to: {saved}")
            except TextAnalyzerError as exc:
                print(f"Error: {exc}", file=sys.stderr)
        elif choice == "9":
            print("Goodbye!")
            return 0
        else:
            print("Invalid choice. Please select a number between 1 and 9.")

        try:
            input("\nPress Enter to continue...")
        except EOFError:
            print("\nGoodbye!")
            return 0
        except KeyboardInterrupt:
            print("\nCancelled.", file=sys.stderr)
            return 130


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning a process exit code."""
    args = _parse_and_validate(argv)

    if args.interactive or (args.file is None and args.text is None):
        return run_interactive(top_limit=args.top)

    try:
        text = load_document(args.file) if args.file is not None else args.text
        report = analyze_text(text, word_limit=args.top, bigram_limit=args.top)

        if args.export is not None:
            saved_path = _export_report(report, args.export, prefer_json=args.json)
            stream = sys.stderr if args.json else sys.stdout
            print(f"Report exported to: {saved_path}", file=stream)

        if args.json:
            print(json.dumps(report_to_dict(report), indent=2, ensure_ascii=False))
        else:
            print(format_full_report(report))
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 130
    except TextAnalyzerError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
