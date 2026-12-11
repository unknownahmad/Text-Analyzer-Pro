"""Compatibility launcher for the Text Analyzer Pro CLI."""

from pathlib import Path
import sys

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from text_analyzer.cli.main import main  # noqa: E402

if __name__ == "__main__":
    main()
