"""Interactive CLI entrypoint for Text Analyzer Pro."""

from text_analyzer.core.sentences import analyze_sentences
from text_analyzer.core.words import get_least_words, get_letter_frequencies, get_top_words
from text_analyzer.exceptions import TextAnalyzerError
from text_analyzer.reporting.formatters import (
    format_least_words,
    format_letter_frequencies,
    format_sentence_stats,
    format_sentiment,
    format_top_words,
)
from text_analyzer.sentiment.analyzer import analyze_sentiment


def welcome() -> str:
    """Display the CLI banner and read initial text input."""
    print("=" * 60)
    print("       📊   T E X T   A N A L Y Z E R   P R O   📊")
    print("=" * 60)
    print("         Analyze words, letters, sentences, and emotion.")
    print("-" * 60)
    print("")

    print("Instructions:")
    print("1. Copy your text.")
    print("2. Paste it below.")
    print("3. Press ENTER.")
    print("")

    return input("PASTE YOUR TEXT HERE:\n>> ")


def menu() -> None:
    """Print the interactive analysis menu."""
    print("\n\n⚙️  ANALYSIS MENU ⚙️")
    print("-" * 28)
    print("1. Top 5 Word Frequency")
    print("2. Letter Frequency (A-Z)")
    print("3. Sentence Count")
    print("4. Sentiment Analysis (Local NLP)")
    print("5. Least 5 Word Frequency")
    print("6. Exit")


def main() -> None:
    """Run the interactive CLI application loop."""
    try:
        user_text = welcome()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        return

    if not user_text.strip():
        print("Error: No text entered. Please restart and paste valid text.")
        return

    while True:
        menu()
        try:
            choice = input("\nSelect an option (1-6): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        try:
            if choice == "1":
                result = get_top_words(user_text)
                print(f"\n{format_top_words(result)}")
            elif choice == "2":
                result = get_letter_frequencies(user_text)
                print(f"\n{format_letter_frequencies(result)}")
            elif choice == "3":
                result = analyze_sentences(user_text)
                print(f"\n{format_sentence_stats(result)}")
            elif choice == "4":
                print("\n🧠 RUNNING NLP SENTIMENT ANALYSIS...")
                result = analyze_sentiment(user_text)
                print(f"\n{format_sentiment(result)}")
            elif choice == "5":
                result = get_least_words(user_text)
                print(f"\n{format_least_words(result)}")
            elif choice == "6":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please select a number between 1 and 6.")
        except TextAnalyzerError as exc:
            print(f"\nError: {exc}")

        try:
            input("\nPress Enter to continue...")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
