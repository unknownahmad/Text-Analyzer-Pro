"""Text Analyzer Pro package."""

from text_analyzer.core.analyzer import analyze_text
from text_analyzer.exceptions import (
    AnalysisError,
    DocumentReadError,
    EmptyDocumentError,
    ExportError,
    TextAnalyzerError,
    UnsupportedFormatError,
)
from text_analyzer.extraction.loader import load_document
from text_analyzer.models import (
    AnalysisReport,
    BigramFrequency,
    LetterAnalysisResult,
    LetterFrequency,
    ReadabilityResult,
    SentenceAnalysisResult,
    SentenceFrequency,
    SentenceSentiment,
    SentenceSentimentSummary,
    SentimentResult,
    WordAnalysisResult,
    WordFrequency,
)

__version__ = "0.3.0"

__all__ = [
    "AnalysisError",
    "AnalysisReport",
    "BigramFrequency",
    "DocumentReadError",
    "EmptyDocumentError",
    "ExportError",
    "LetterAnalysisResult",
    "LetterFrequency",
    "ReadabilityResult",
    "SentenceAnalysisResult",
    "SentenceFrequency",
    "SentenceSentiment",
    "SentenceSentimentSummary",
    "SentimentResult",
    "TextAnalyzerError",
    "UnsupportedFormatError",
    "WordAnalysisResult",
    "WordFrequency",
    "__version__",
    "analyze_text",
    "load_document",
]
