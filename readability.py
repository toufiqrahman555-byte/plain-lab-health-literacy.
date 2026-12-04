"""Readability metrics engine (Flesch-Kincaid Grade Level & Reading Ease)."""

import re
from typing import Dict, List


_VOWEL_GROUP_RE = re.compile(r"[aeiouy]+", re.IGNORECASE)
_SENTENCE_SPLIT_RE = re.compile(r"(?<!\d)[.!?]+(?:\s+|$)")
_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[./'-][A-Za-z0-9]+)*")


def count_syllables(word: str) -> int:
    """Estimate English syllable count for a token."""
    cleaned = re.sub(r"[^a-zA-Z]", "", word).lower()
    if not cleaned:
        # Numeric or unit-only tokens (e.g., "118", "%") count as 1 short syllable.
        return 1
    if len(cleaned) <= 3:
        return 1

    # Remove silent trailing 'e', 'es', 'ed' unless it is the only vowel cluster.
    trimmed = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", cleaned)
    trimmed = re.sub(r"^y", "", trimmed)
    groups = _VOWEL_GROUP_RE.findall(trimmed)
    return max(1, len(groups))


def split_sentences(text: str) -> List[str]:
    """Split text into sentences without breaking on decimal numbers like 6.1."""
    raw = _SENTENCE_SPLIT_RE.split(text.strip())
    return [s.strip() for s in raw if s.strip() and re.search(r"[A-Za-z0-9]", s)]


def extract_words(text: str) -> List[str]:
    """Extract word and numeric tokens from text."""
    return _WORD_RE.findall(text)


def compute_readability(text: str) -> Dict[str, float]:
    """Compute Flesch-Kincaid Grade Level, Reading Ease, and supporting counts."""
    sentences = split_sentences(text)
    words = extract_words(text)
    sentence_count = max(1, len(sentences))
    word_count = max(1, len(words))

    syllables = sum(count_syllables(w) for w in words)
    complex_words = sum(1 for w in words if re.search(r"[A-Za-z]", w) and count_syllables(w) >= 3)

    words_per_sentence = word_count / sentence_count
    syllables_per_word = syllables / word_count

    fk_grade = 0.39 * words_per_sentence + 11.8 * syllables_per_word - 15.59
    flesch_ease = 206.835 - 1.015 * words_per_sentence - 84.6 * syllables_per_word

    return {
        "flesch_kincaid_grade": round(max(0.0, fk_grade), 2),
        "flesch_reading_ease": round(max(0.0, min(100.0, flesch_ease)), 2),
        "sentence_count": len(sentences),
        "word_count": len(words),
        "syllable_count": syllables,
        "avg_words_per_sentence": round(words_per_sentence, 2),
        "avg_syllables_per_word": round(syllables_per_word, 2),
        "complex_word_count": complex_words,
    }


def compare_readability(baseline_text: str, adapted_text: str) -> Dict[str, float]:
    """Compare adapted text readability against the original clinical baseline."""
    baseline = compute_readability(baseline_text)
    adapted = compute_readability(adapted_text)
    grade_reduction = round(baseline["flesch_kincaid_grade"] - adapted["flesch_kincaid_grade"], 2)
    ease_gain = round(adapted["flesch_reading_ease"] - baseline["flesch_reading_ease"], 2)
    return {
        "baseline_grade": baseline["flesch_kincaid_grade"],
        "adapted_grade": adapted["flesch_kincaid_grade"],
        "grade_reduction": grade_reduction,
        "baseline_ease": baseline["flesch_reading_ease"],
        "adapted_ease": adapted["flesch_reading_ease"],
        "ease_gain": ease_gain,
    }
