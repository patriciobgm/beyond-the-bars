"""Transparent vocabulary statistics."""

from __future__ import annotations

from collections import Counter

import pandas as pd


def vocabulary_metrics(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate per-rapper bar, token, uniqueness, and repetition metrics.

    A repeated word is a type occurring at least twice. Repeated occurrences
    count all tokens beyond the first instance of each repeated type.
    """
    records = []
    for rapper, group in frame.groupby("rapper", sort=False):
        tokens = [token for row in group["vocabulary_tokens"] for token in row]
        counts = Counter(tokens)
        total = len(tokens)
        unique = len(counts)
        records.append({
            "rapper": rapper,
            "total_bars": len(group),
            "total_words": total,
            "unique_words": unique,
            "distinct_repeated_words": sum(value >= 2 for value in counts.values()),
            "repeated_word_occurrences": sum(max(0, value - 1) for value in counts.values()),
            "average_words_per_bar": total / len(group) if len(group) else 0.0,
        })
    return pd.DataFrame(records)
