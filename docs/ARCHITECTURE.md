# Architecture Overview

Text Analyzer Pro is a local Python desktop and CLI application structured around a `src/` package layout (`text_analyzer`). Core analysis, extraction, sentiment, and reporting modules are strictly decoupled from both the CLI and CustomTkinter GUI.

## Package Layout

```text
src/text_analyzer/
├── __init__.py              # Public package API and __version__ ("0.3.0")
├── exceptions.py            # Typed domain exceptions (DocumentReadError, ExportError, etc.)
├── models.py                # Frozen dataclass models and AnalysisReport
├── extraction/
│   └── loader.py            # Document validation and .txt / .pdf / .docx extraction
├── core/
│   ├── stopwords.py         # Curated English stop-word set
│   ├── tokenizer.py         # Lowercase contraction-aware word tokenizer
│   ├── sentences.py         # Regex-based sentence segmentation and length stats
│   ├── words.py             # Word counts, lexical diversity, frequencies, sentence-scoped bigrams, letters
│   ├── readability.py       # Syllable heuristic + Flesch Reading Ease / Grade Level
│   └── analyzer.py          # Central analyze_text() coordinator
├── sentiment/
│   └── analyzer.py          # Lexicon-based TextBlob PatternAnalyzer wrapper
├── reporting/
│   ├── formatters.py        # Shared plain-text report formatters
│   └── exporters.py         # Standard-library UTF-8 JSON and CSV exporters
├── cli/
│   └── main.py              # argparse CLI and multiline interactive menu
└── gui/
    ├── theme.py             # Dark-theme colors and typography tokens
    ├── charts.py            # Pure Matplotlib OO API figure builders
    ├── worker.py            # Lock-synchronized BackgroundTaskRunner (daemon thread + queue)
    ├── panels.py            # Reusable KpiCard, ChartFrame, and SectionTextBox widgets
    └── app.py               # TextAnalyzerApp(ctk.CTk) window and UI event wiring
```

Root compatibility launchers ([`gui.py`](../gui.py) and [`main.py`](../main.py)) prepend `src/` to `sys.path` when needed and delegate to `text_analyzer.gui.app:main` and `text_analyzer.cli.main:main` without executing on import.

## Dependency Flow

```mermaid
flowchart TD
    GUI["gui/app.py & panels.py"] --> CHARTS["gui/charts.py (Matplotlib OO)"]
    GUI --> WORKER["gui/worker.py (Thread + Queue)"]
    GUI --> CORE["core/analyzer.py"]
    GUI --> LOADER["extraction/loader.py"]
    GUI --> REPORT["reporting/ (formatters & exporters)"]

    CLI["cli/main.py (argparse + interactive)"] --> CORE
    CLI --> LOADER
    CLI --> REPORT

    CORE --> WORDS["core/words.py"]
    CORE --> SENTENCES["core/sentences.py"]
    CORE --> READ["core/readability.py"]
    CORE --> SENTIMENT["sentiment/analyzer.py"]

    WORDS --> TOK["core/tokenizer.py"]
    WORDS --> STOP["core/stopwords.py"]
    WORDS --> SENTENCES
    SENTENCES --> TOK
    READ --> WORDS
    READ --> SENTENCES

    CORE --> MODELS["models.py & exceptions.py"]
    LOADER --> MODELS
    SENTIMENT --> MODELS
    REPORT --> MODELS
```

## Key Subsystems

### 1. Document Extraction (`extraction/loader.py`)
- `validate_file()` verifies existence, regular-file status, supported extensions (`.txt`, `.pdf`, `.docx`), non-empty size, and a default 10 MB size safeguard (`DEFAULT_MAX_FILE_SIZE_BYTES`).
- **TXT**: Rejects null-byte binary files and decodes using `utf-8-sig` with a `cp1252` fallback.
- **DOCX**: Extracts text from both `doc.paragraphs` and `doc.tables` via `python-docx`.
- **PDF**: Extracts selectable text via `pypdf.PdfReader`, guards against `None` page output, handles encrypted PDFs, and raises `EmptyDocumentError` on blank or scanned PDFs (no OCR).
- Errors raise `UnsupportedFormatError`, `EmptyDocumentError`, or `DocumentReadError` rather than returning error strings.

### 2. Core Analysis Pipeline (`core/`)
- **Tokenization (`core/tokenizer.py`)**: Normalizes curly apostrophes and matches alphabetic/Unicode words while preserving contractions (`don't`, `it's`) and excluding standalone numbers and underscore-joined identifiers (`123_abc`, `snake_case`).
- **Sentence Segmentation (`core/sentences.py`)**: `split_sentences()` preserves original sentence casing and protects common abbreviations (`Dr.`, `U.S.A.`, `e.g.`, `i.e.`), decimals, URLs, emails, and ellipses before splitting on terminal punctuation or blank lines.
- **Word & Bigram Analytics (`core/words.py`)**: Computes `total_words`, `unique_words`, `lexical_diversity` (Type-Token Ratio), and `average_word_length` over all tokens; filters `ENGLISH_STOP_WORDS` for `top_words`, `least_words`, and sentence-scoped `top_bigrams` (bigrams never cross sentence/paragraph boundaries and never bridge across removed stopwords).
- **Readability (`core/readability.py`)**: Estimates syllables using a vowel-group heuristic (`count_syllables()`) and computes English-calibrated **Flesch Reading Ease** and **Flesch-Kincaid Grade Level**, returning zeros safely on empty input.
- **Coordinator (`core/analyzer.py`)**: `analyze_text(text, word_limit=5, sentence_limit=3, bigram_limit=5)` validates input and assembles a single immutable `AnalysisReport`.

### 3. Sentiment Analysis (`sentiment/analyzer.py`)
- Uses `TextBlob(text).sentiment` (`PatternAnalyzer`), which is a **lexicon/rule-based** approach rather than a trained machine-learning model or external API.
- Thresholds: `polarity > 0.1` -> `Positive`, `< -0.1` -> `Negative`, else `Neutral`; `subjectivity < 0.5` -> `Objective (Fact-based)`, else `Subjective (Opinion-based)`.

### 4. Data Models & Reporting (`models.py`, `reporting/`)
- `models.py` defines frozen dataclasses (`WordAnalysisResult`, `LetterAnalysisResult`, `SentenceAnalysisResult`, `ReadabilityResult`, `SentimentResult`, `AnalysisReport`) free of UI formatting.
- `reporting/formatters.py` renders human-readable sections shared by both CLI and GUI.
- `reporting/exporters.py` exports `AnalysisReport` to UTF-8 JSON (`export_report_to_json`) and UTF-8 CSV (`export_report_to_csv` with headers `section,metric,item,value,secondary_value,label`), raising `ExportError` on failure.

### 5. CLI Architecture (`cli/main.py`)
- Uses `argparse` for file/text input, `--top`, `--json`, `--export`, and `--interactive` flags, enforcing mutually exclusive input/mode checks with standard exit codes (`0` success, `1` domain error, `2` CLI usage error, `130` `KeyboardInterrupt`).
- Interactive mode reads multiline input terminated by `END` or `EOF` (`Ctrl+D`) and reuses `analyze_text()`, `formatters`, and `exporters`.

### 6. GUI Architecture & Background Processing (`gui/`)
- **Import Safety**: Importing `gui.py` or any module under `text_analyzer.gui` never initializes a Tk root; the `TextAnalyzerApp(ctk.CTk)` window is created only when `main()` executes.
- **Visual & Chart Separation**: `gui/charts.py` uses Matplotlib's object-oriented `Figure` API (`no pyplot`) styled from `gui/theme.py`, and `ChartFrame` in `gui/panels.py` destroys previous Tk chart widgets before embedding new `FigureCanvasTkAgg` canvases.
- **Responsive Concurrency (`gui/worker.py`)**: `BackgroundTaskRunner` runs `load_document()` and `analyze_text()` on a `daemon=True` thread. All shared state (`_busy`, `_queue`, `_stopped`) is guarded by a `threading.Lock`: the worker enqueues `TaskResult` *before* clearing `_busy`, and `is_busy` remains `True` while `_busy or not _queue.empty()`, preventing missed results. The UI thread polls via `self.after(50, self._poll_worker)` and cancels polling + stops the runner on `WM_DELETE_WINDOW` (`on_close()`).
