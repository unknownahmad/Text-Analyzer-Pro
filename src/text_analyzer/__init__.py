"""Text Analyzer Pro package."""

from text_analyzer.core.analyzer import analyze_text
from text_analyzer.exceptions import (
    AnalysisError,
    DocumentReadError,
    EmptyDocumentError,
    TextAnalyzerError,
    UnsupportedFormatError,
)
from text_analyzer.extraction.loader import load_document
from text_analyzer.models import (
    AnalysisReport,
    LetterAnalysisResult,
    LetterFrequency,
    SentenceAnalysisResult,
    SentenceFrequency,
    SentimentResult,
    WordAnalysisResult,
    WordFrequency,
)

__version__ = "0.2.0"

__all__ = [
    "AnalysisError",
    "AnalysisReport",
    "DocumentReadError",
    "EmptyDocumentError",
    "LetterAnalysisResult",
    "LetterFrequency",
    "SentenceAnalysisResult",
    "SentenceFrequency",
    "SentimentResult",
    "TextAnalyzerError",
    "UnsupportedFormatError",
    "WordAnalysisResult",
    "WordFrequency",
    "__version__",
    "analyze_text",
    "load_document",
]
