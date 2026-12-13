# Text Analyzer Pro

A local Python desktop and command-line text analysis application for document extraction, lexical statistics, English readability estimation, lexicon-based sentiment scoring, and structured JSON/CSV reporting.

---

## Overview

**Text Analyzer Pro** (`v0.3.0`) processes pasted text or local `.txt`, `.pdf`, and `.docx` documents completely offline—without external AI APIs, cloud services, or a web server. It shares a unified `src/text_analyzer/` analysis pipeline across both a redesigned dark-mode **CustomTkinter** desktop dashboard (with embedded Matplotlib visualizations and background worker execution) and an **`argparse`-powered CLI**.

---

## Key Features

- **Document Extraction (`.txt`, `.pdf`, `.docx`)**
  - `.txt`: UTF-8 (`utf-8-sig`) with Windows-1252 (`cp1252`) fallback and binary null-byte rejection.
  - `.docx`: Extracts both paragraphs and table cells via `python-docx`.
  - `.pdf`: Extracts selectable text layers via `pypdf`, guards against blank/`None` pages, detects encrypted PDFs, and rejects image-only/scanned PDFs with explicit error messages.
  - Enforces extension validation and a 10 MB default file size safeguard.
- **Word & Lexical Analysis**
  - Contraction-aware, Unicode-friendly tokenization (`don't`, `it's`, `café`) that excludes standalone numbers and underscore-joined identifiers (`2026`, `snake_case`).
  - Total words, unique words, lexical diversity (Type-Token Ratio), and average word length (stopwords included).
  - Top-N most frequent words, least frequent words, and sentence-scoped bigrams (curated English stopwords excluded by default, without bridging across sentence boundaries or removed stopwords).
- **Sentence Analysis**
  - Heuristic sentence segmentation preserving original sentence casing while protecting common abbreviations (`Dr.`, `U.S.A.`, `e.g.`, `i.e.`), decimals, URLs, emails, ellipses, and paragraph breaks.
  - Total sentence count, average sentence length (in words), and most frequent recurring sentences.
- **English Readability Metrics**
  - Vowel-group syllable estimation (`count_syllables`) with silent-`e` handling.
  - **Flesch Reading Ease** and **Flesch-Kincaid Grade Level** estimates, total syllables, and average syllables per word.
- **Sentiment Analysis**
  - Offline polarity (`[-1.0, +1.0]`: `Positive`, `Negative`, `Neutral`) and subjectivity (`[0.0, 1.0]`: `Objective`, `Subjective`) using TextBlob's rule- and lexicon-based `PatternAnalyzer`.
- **Letter Frequency**
  - Alphabetically sorted character frequency distribution across alphabetic characters.
- **Desktop GUI**
  - Dark-mode CustomTkinter workbench with sidebar navigation across 6 views (**Overview**, **Word Analysis**, **Sentence Analysis**, **Readability**, **Sentiment**, **Letter Frequency**).
  - Summary KPI cards, embedded Matplotlib charts, configurable Top-N selector (`3`–`20`), clipboard copy, JSON/CSV export dialogs, and lock-synchronized background worker execution via `after()` polling so the UI stays responsive.
- **Command-Line Interface (CLI)**
  - `argparse` interface supporting file input, `--text`, `--top`, `--json`, `--export` (`.json`/`.csv`), and `--interactive` multiline menu mode (`END` sentinel or `Ctrl+D`).
- **JSON & CSV Exports**
  - Standard-library UTF-8 exporters producing complete structured JSON reports and flat tabular CSV files (`section,metric,item,value,secondary_value,label`).

---

## Technology Stack

- **Language**: Python 3.12+ (verified on Python `3.12.16` and `3.14.0`)
- **Desktop GUI**: CustomTkinter (`customtkinter`)
- **Visualizations**: Matplotlib (`matplotlib`, object-oriented `FigureCanvasTkAgg`)
- **NLP / Sentiment**: TextBlob (`textblob` default `PatternAnalyzer`, lexicon-based)
- **Document Parsing**: `pypdf`, `python-docx`
- **Tooling & Testing**: `pytest`, `pytest-cov`, `ruff`, GitHub Actions CI

---

## Screenshots

All screenshots below show the desktop application analyzing the same manually entered sample text.

### Overview Dashboard
![Text Analyzer Pro Overview Dashboard](docs/screenshots/overview.png)

### Word Analysis
![Text Analyzer Pro Word Analysis](docs/screenshots/word_analysis.png)

### Readability
![Text Analyzer Pro Readability](docs/screenshots/readability.png)

### Sentiment Analysis
![Text Analyzer Pro Sentiment Analysis](docs/screenshots/sentiment.png)

### Letter Frequency
![Text Analyzer Pro Letter Frequency](docs/screenshots/letter_frequency.png)

---

## Installation

Create and activate a virtual environment (Python `>= 3.12`), then install the package:

```bash
git clone https://github.com/unknownahmad/text-analyzer-tool.git
cd text-analyzer-tool

python3 -m venv .venv
source .venv/bin/activate

# Runtime installation
python -m pip install --upgrade pip
python -m pip install -e .

# Or install with development/test tools (pytest, pytest-cov, ruff)
python -m pip install -e ".[dev]"
```

*(Alternatively, install dependencies directly from `requirements.txt` or `requirements-dev.txt`.)*

---

## Launching the Desktop Application

```bash
text-analyzer-gui
# or using the root launcher:
python gui.py
# or as a module:
python -m text_analyzer.gui.app
```

---

## CLI Usage Examples

```bash
# Analyze a document (.txt, .pdf, or .docx)
text-analyzer-cli examples/sample_review.txt --top 3

# Analyze direct text
text-analyzer-cli --text "Data science tooling works reliably." --top 3

# Output structured JSON to stdout and save to file
text-analyzer-cli examples/sample_review.txt --json --export report.json

# Print formatted report and export flat CSV
python main.py examples/sample_review.txt --export report.csv

# Launch interactive multiline mode (terminate input with END or Ctrl+D)
text-analyzer-cli --interactive --top 5
```

See [docs/USAGE.md](docs/USAGE.md) for full CLI flag rules, exit codes, and export schemas.

### Example Output (`text-analyzer-cli examples/sample_review.txt --top 3`)

*(Using the synthetic sample product review in [examples/sample_review.txt](examples/sample_review.txt):)*

```text
WORD SUMMARY:
-------------------------
Total Words: 156
Unique Words: 115
Lexical Diversity (TTR): 0.74
Average Word Length: 5.29 chars

TOP 3 WORDS:
-------------------------
'absolutely': 2
'completely': 2
'data': 2

LEAST 3 WORDS:
-------------------------
'absolute': 1
'amazed': 1
'annoyed': 1

TOP 3 BIGRAMS:
-------------------------
'absolute brilliance': 1
'absolutely incredible': 1
'absolutely love': 1
...
SENTENCE STATS:
-------------------------
Total Sentences: 9
Average Sentence Length: 17.33 words
...
READABILITY (ENGLISH ESTIMATE):
-------------------------
Flesch Reading Ease: 36.31
Flesch-Kincaid Grade: 12.50
Total Syllables: 282
Avg Syllables / Word: 1.81

SENTIMENT ANALYSIS:
-------------------------
Sentiment: Neutral (0.03)
Tone: Subjective (Opinion-based) (0.66)
```

---

## Testing & Continuous Integration

The test suite contains **83 automated tests** covering word/bigram analytics, sentence segmentation, readability formulas, sentiment thresholds, TXT/DOCX/PDF extraction edge cases, JSON/CSV exporters, CLI behavior, GUI import safety, Matplotlib chart builders, and worker thread synchronization.

```bash
# Run linter
ruff check src tests gui.py main.py

# Run full test suite with coverage
pytest --cov=text_analyzer --cov-report=term-missing
```

GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs Ruff and pytest with coverage on `push` to `main` and on `pull_request` across Python **`3.12`** and **`3.14`**.

---

## Architecture Overview

```text
text-analyzer-tool/
├── .github/workflows/ci.yml     # CI pipeline (Ruff + pytest on Python 3.12 & 3.14)
├── docs/
│   ├── ARCHITECTURE.md          # Detailed package & concurrency architecture
│   ├── USAGE.md                 # GUI, CLI, and export schema guide
│   └── screenshots/             # Desktop application screenshots
├── examples/
│   └── sample_review.txt        # Synthetic mixed-sentiment sample document
├── src/text_analyzer/
│   ├── core/                    # Tokenization, stopwords, words, sentences, readability, analyzer
│   ├── extraction/              # TXT, PDF, DOCX document loader & validation
│   ├── sentiment/               # TextBlob PatternAnalyzer wrapper
│   ├── reporting/               # Shared formatters and JSON/CSV exporters
│   ├── cli/                     # argparse CLI & multiline interactive menu
│   ├── gui/                     # CustomTkinter dashboard, Matplotlib charts, background worker
│   ├── exceptions.py            # Typed exception hierarchy
│   └── models.py                # Frozen dataclass result models
├── tests/                       # 83-test pytest suite
├── gui.py                       # Root GUI compatibility launcher
├── main.py                      # Root CLI compatibility launcher
└── pyproject.toml               # Package metadata, dependencies, Ruff & pytest config
```

For module boundaries, data flow, and concurrency details, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Known Limitations & Scope

- **No OCR for scanned PDFs**: Only PDFs with an embedded selectable text layer are supported; image-only PDFs raise `EmptyDocumentError`.
- **English-focused readability**: Flesch Reading Ease, Flesch-Kincaid Grade Level, and the vowel-group syllable counter are heuristic estimates calibrated for English prose, not language-independent assessments.
- **Lexicon-based sentiment**: TextBlob's `PatternAnalyzer` uses rule/lexicon scoring rather than a trained machine-learning model, so mixed-sentiment paragraphs can average toward neutral and sarcasm/domain slang may not be captured.
- **Heuristic sentence splitting**: Regex rules handle common abbreviations, decimals, and URLs, but unusual punctuation or uncommon abbreviations may still split imperfectly.
- **Single-document scope**: Analyzes one document or text block at a time (no folder/batch-directory processing).
- **GUI Top-N selector**: Changing the Top-N dropdown in the GUI takes effect on the next **Analyze Text** run or file load.
- **Sample file**: `examples/sample_review.txt` is a synthetic example created for testing and demonstrations, not an empirical dataset.

---

## Project Status

**Current version**: `0.3.0` — Core refactoring, analytics, JSON/CSV exports, automated tests, CI, upgraded CLI, redesigned CustomTkinter GUI, documentation, and desktop screenshots are complete.
