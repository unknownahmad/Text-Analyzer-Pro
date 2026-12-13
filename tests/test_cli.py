"""Tests for the upgraded argparse and interactive CLI."""

import csv
import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import create_docx_file, create_txt_file
from text_analyzer.cli.main import main


def test_cli_file_analysis_txt_and_docx(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    sample_review_text: str,
) -> None:
    txt_file = create_txt_file(tmp_path / "review.txt", sample_review_text)
    exit_code = main([str(txt_file)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "WORD SUMMARY:" in captured.out
    assert "READABILITY (ENGLISH ESTIMATE):" in captured.out
    assert "SENTIMENT ANALYSIS:" in captured.out

    docx_file = create_docx_file(
        tmp_path / "notes.docx",
        paragraphs=["Python analytics works reliably."],
        tables=[[["Row", "Value"], ["Score", "High"]]],
    )
    assert main([str(docx_file), "--top", "2"]) == 0
    docx_out = capsys.readouterr().out
    assert "TOP 2 WORDS:" in docx_out


def test_cli_direct_text_and_configurable_top(capsys: pytest.CaptureFixture[str]) -> None:
    text = "Alpha beta alpha gamma alpha delta."
    exit_code = main(["--text", text, "--top", "2"])
    out = capsys.readouterr().out

    assert exit_code == 0
    assert "TOP 2 WORDS:" in out
    assert "LEAST 2 WORDS:" in out
    assert "'alpha': 3" in out


def test_cli_json_output_and_export(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    src_file = create_txt_file(tmp_path / "doc.txt", "Great Python tooling! Clear analytics.")
    json_out = tmp_path / "report.json"

    exit_code = main([str(src_file), "--json", "--export", str(json_out)])
    captured = capsys.readouterr()

    assert exit_code == 0
    payload = json.loads(captured.out)
    assert payload["words"]["total_words"] == 5
    assert json_out.exists()
    assert json.loads(json_out.read_text(encoding="utf-8")) == payload
    assert "Report exported to:" in captured.err


def test_cli_csv_export_and_bad_export_extension(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    csv_out = tmp_path / "report.csv"
    exit_code = main(["--text", "Simple clean sentence.", "--export", str(csv_out)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Report exported to:" in captured.out
    with csv_out.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert rows[0] == ["section", "metric", "item", "value", "secondary_value", "label"]

    bad_out = tmp_path / "report.xml"
    assert main(["--text", "Simple clean sentence.", "--export", str(bad_out)]) == 1
    assert "Unsupported export format" in capsys.readouterr().err


@pytest.mark.parametrize(
    "argv",
    [
        ["--top", "0", "--text", "Hello world."],
        ["--top", "-3", "--text", "Hello world."],
        ["sample.txt", "--text", "Hello world."],
        ["--interactive", "sample.txt"],
        ["--interactive", "--text", "Hello world."],
        ["--interactive", "--json"],
        ["--json"],
        ["--export", "out.json"],
    ],
)
def test_cli_argument_validation_and_conflicts(argv: list[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(argv)
    assert exc_info.value.code == 2


def test_cli_error_cases(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(tmp_path / "missing.txt")]) == 1
    assert "Error:" in capsys.readouterr().err

    bad_ext = create_txt_file(tmp_path / "data.csv", "a,b,c")
    assert main([str(bad_ext)]) == 1
    assert "Unsupported file format" in capsys.readouterr().err

    empty_file = create_txt_file(tmp_path / "empty.txt", "")
    assert main([str(empty_file)]) == 1
    assert "empty" in capsys.readouterr().err.lower()

    assert main(["--text", "   \n\t "]) == 1
    assert "empty" in capsys.readouterr().err.lower()


def test_cli_multiline_interactive_with_end_sentinel(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    export_path = tmp_path / "interactive.json"
    scripted = "\n".join(
        [
            "First line is wonderful.",
            "Second line analyzes Python.",
            "END",
            "1",
            "",
            "6",
            "",
            "8",
            str(export_path),
            "",
            "9",
        ]
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO(scripted))

    exit_code = main(["--interactive", "--top", "3"])
    out = capsys.readouterr().out

    assert exit_code == 0
    assert "TOP 3 WORDS:" in out
    assert "READABILITY (ENGLISH ESTIMATE):" in out
    assert "Goodbye!" in out
    assert export_path.exists()


def test_cli_interactive_eof_and_empty_eof(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Multiline input terminated directly by EOF, then EOF at menu prompt
    monkeypatch.setattr(sys, "stdin", io.StringIO("Line one.\nLine two."))
    assert main(["--interactive"]) == 0
    assert "Goodbye!" in capsys.readouterr().out

    # Empty input on immediate EOF
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert main(["--interactive"]) == 1
    assert "No text entered" in capsys.readouterr().err


def test_cli_keyboard_interrupt(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def raise_interrupt(_prompt: str = "") -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", raise_interrupt)
    assert main([]) == 130
    assert "Cancelled." in capsys.readouterr().err


def test_root_main_launcher_subprocess(tmp_path: Path) -> None:
    sample = create_txt_file(tmp_path / "note.txt", "Python CLI launcher works smoothly.")
    proc = subprocess.run(
        [sys.executable, "main.py", str(sample), "--json"],
        text=True,
        capture_output=True,
        timeout=15,
    )
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["words"]["total_words"] == 5
