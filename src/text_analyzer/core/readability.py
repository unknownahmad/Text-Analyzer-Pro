"""English-focused readability estimation using Flesch formulas.

Notes:
    - Flesch Reading Ease and Flesch-Kincaid Grade Level are calibrated for
      English prose and are NOT language-independent.
    - Syllable counts and readability scores are heuristic estimates, not
      definitive linguistic assessments.
"""

import re

from text_analyzer.core.sentences import split_sentences
from text_analyzer.core.words import tokenize_words
from text_analyzer.exceptions import AnalysisError
from text_analyzer.models import ReadabilityResult

_VOWEL_GROUP_PATTERN = re.compile(r"[aeiouy]+")
_VOWELS = frozenset("aeiouy")


def count_syllables(word: str) -> int:
    """Estimate the number of syllables in an English word.

    Uses a lightweight vowel-group heuristic:
    1. Retain only alphabetic characters and lowercase the word.
    2. Words of 3 or fewer letters default to 1 syllable.
    3. Strip a silent trailing 'e' unless the word ends in a consonant + 'le'.
    4. Count contiguous vowel groups ([aeiouy]+), with a minimum of 1 syllable.
    """
    if not isinstance(word, str):
        raise AnalysisError("Word must be a string.")

    cleaned = "".join(char for char in word.lower() if char.isalpha())
    if not cleaned:
        return 0
    if len(cleaned) <= 3:
        return 1

    if cleaned.endswith("e"):
        keep_le = len(cleaned) >= 3 and cleaned.endswith("le") and cleaned[-3] not in _VOWELS
        if not keep_le:
            cleaned = cleaned[:-1]

    groups = _VOWEL_GROUP_PATTERN.findall(cleaned)
    return max(1, len(groups))


def analyze_readability(text: str) -> ReadabilityResult:
    """Estimate English readability via Flesch Reading Ease and Flesch-Kincaid Grade.

    Formulas (English prose):
        Flesch Reading Ease = 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)
        Flesch-Kincaid Grade = 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59

    Returns zeros safely if the input contains no analyzable words or sentences.
    """
    if not isinstance(text, str):
        raise AnalysisError("Input text must be a string.")

    sentences = split_sentences(text)
    tokens = tokenize_words(text)
    sentence_count = len(sentences)
    word_count = len(tokens)

    if sentence_count == 0 or word_count == 0:
        return ReadabilityResult(
            flesch_reading_ease=0.0,
            flesch_kincaid_grade=0.0,
            total_syllables=0,
            average_syllables_per_word=0.0,
        )

    total_syllables = sum(count_syllables(token) for token in tokens)
    words_per_sentence = word_count / sentence_count
    syllables_per_word = total_syllables / word_count

    reading_ease = 206.835 - (1.015 * words_per_sentence) - (84.6 * syllables_per_word)
    grade_level = (0.39 * words_per_sentence) + (11.8 * syllables_per_word) - 15.59

    return ReadabilityResult(
        flesch_reading_ease=reading_ease,
        flesch_kincaid_grade=grade_level,
        total_syllables=total_syllables,
        average_syllables_per_word=syllables_per_word,
    )
