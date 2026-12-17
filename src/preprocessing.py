"""Multilingual preprocessing that preserves task-specific token streams."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

TOKEN_PATTERN = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", flags=re.UNICODE)


def normalize_text(text: str) -> str:
    """Apply NFKC Unicode, lowercase, and normalized whitespace."""
    normalized = unicodedata.normalize("NFKC", str(text)).replace("’", "'")
    return " ".join(normalized.lower().split())


def tokenize(text: str) -> list[str]:
    """Tokenize words while retaining internal apostrophes in contractions."""
    return [token.replace("’", "'") for token in TOKEN_PATTERN.findall(normalize_text(text))]


def load_stopwords(paths: list[str | Path]) -> set[str]:
    """Load customizable one-entry-per-line stop-word files."""
    words: set[str] = set()
    for path in paths:
        with Path(path).open(encoding="utf-8") as handle:
            words.update(
                normalize_text(line) for line in handle
                if line.strip() and not line.lstrip().startswith("#")
            )
    return words


def preprocess_transcript(frame: pd.DataFrame, stopwords: set[str]) -> pd.DataFrame:
    """Add independent token collections without modifying original text.

    vocabulary/frequency tokens exclude stop words; rhyme and rebuttal tokens
    retain them because removal can corrupt endings and phrase meaning.
    """
    result = frame.copy()
    result["normalized_text"] = result["original_text"].map(normalize_text)
    result["all_tokens"] = result["original_text"].map(tokenize)
    result["vocabulary_tokens"] = result["all_tokens"].map(
        lambda tokens: [token for token in tokens if token not in stopwords]
    )
    result["frequency_tokens"] = result["vocabulary_tokens"].map(list)
    result["rhyme_tokens"] = result["all_tokens"].map(list)
    result["rebuttal_tokens"] = result["all_tokens"].map(list)
    return result
