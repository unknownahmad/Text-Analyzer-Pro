# Usage Guide

## 1. Desktop GUI

Launch the CustomTkinter application using any of the following commands (with the virtual environment activated):

```bash
text-analyzer-gui
# or: python gui.py
# or: python -m text_analyzer.gui.app
```

### Typical Workflow
1. **Load text**: Click **Open File** to select a `.txt`, `.pdf`, or `.docx` document (extraction and analysis run automatically in the background), or paste text into the input box and click **Analyze Text**.
2. **Adjust Top-N**: Use the **TOP-N RESULTS** dropdown (`3`, `5`, `10`, `15`, `20`) in the sidebar. The chosen limit applies on the next **Analyze Text** run or file load.
3. **Inspect views**: Switch between **Overview**, **Word Analysis**, **Sentence Analysis**, **Readability**, **Sentiment**, and **Letter Frequency** in the left sidebar.
4. **Copy or export**: Use **Copy Results** (copies the full formatted text report to the clipboard), **Export JSON**, or **Export CSV** in the sidebar.
5. **Reset**: Click **Clear** to reset input text, KPI cards, charts, and report state.

---

## 2. Command-Line Interface (CLI)

Launch with `text-analyzer-cli`, `python main.py`, or `python -m text_analyzer.cli.main`.

### Analyze a File
```bash
text-analyzer-cli examples/sample_review.txt
text-analyzer-cli examples/sample_review.txt --top 10
```

### Analyze Direct Text
```bash
text-analyzer-cli --text "Python analytics tools make text inspection fast and reproducible." --top 3
```

### JSON Output & File Export
```bash
# Print full structured JSON to stdout
text-analyzer-cli examples/sample_review.txt --json

# Print JSON to stdout and also write report.json
text-analyzer-cli examples/sample_review.txt --json --export report.json

# Print formatted report to stdout and export report.csv
text-analyzer-cli examples/sample_review.txt --export report.csv
```

### Interactive Multiline Mode
Running with no arguments or `--interactive` opens the interactive menu:
```bash
text-analyzer-cli --interactive --top 5
```
- Paste single-line or multiline text, then type `END` on its own line (or press `Ctrl+D`) to submit.
- Select options `1`–`8` to view individual sections, the full report, or export JSON/CSV; press `9` to exit.

### Argument Rules & Exit Codes
- `file` and `--text` are mutually exclusive.
- `--interactive` cannot be combined with `file`, `--text`, `--json`, or `--export`.
- `--json` and `--export` require either `file` or `--text`.
- `--top` must be `>= 1`.
- Exit codes: `0` success, `1` file/analysis/export error, `2` invalid CLI arguments, `130` interrupted (`Ctrl+C`).

---

## 3. Export Schemas

### JSON (`export_report_to_json`)
Writes UTF-8 formatted JSON (`indent=2`) matching `AnalysisReport`:
- `words`: `top_words`, `least_words`, `total_words`, `unique_words`, `lexical_diversity`, `average_word_length`, `top_bigrams`
- `letters`: `frequencies`
- `sentences`: `total_sentences`, `top_sentences`, `average_sentence_length`
- `sentiment`: `polarity`, `subjectivity`, `sentiment_label`, `subjectivity_label`
- `readability`: `flesch_reading_ease`, `flesch_kincaid_grade`, `total_syllables`, `average_syllables_per_word`
- `word_limit`, `sentence_limit`, `bigram_limit`

### CSV (`export_report_to_csv`)
Writes UTF-8 CSV with columns:
```text
section,metric,item,value,secondary_value,label
```
Sections emitted: `summary`, `readability`, `document_sentiment`, `top_words`, `least_words`, `top_bigrams`, `letter_frequencies`, and `top_sentences`.
