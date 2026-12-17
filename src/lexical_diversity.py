"""Type-token ratio and optional equal-length comparison."""

from __future__ import annotations

import pandas as pd


def lexical_diversity(frame: pd.DataFrame) -> pd.DataFrame:
    """Compute TTR = unique vocabulary tokens / vocabulary tokens * 100."""
    rows = []
    streams: dict[str, list[str]] = {}
    for rapper, group in frame.groupby("rapper", sort=False):
        tokens = [token for values in group["vocabulary_tokens"] for token in values]
        streams[str(rapper)] = tokens
    equal_length = min((len(tokens) for tokens in streams.values()), default=0)
    for rapper, tokens in streams.items():
        total = len(tokens)
        sample = tokens[:equal_length]
        rows.append({
            "rapper": rapper,
            "total_words": total,
            "unique_words": len(set(tokens)),
            "ttr_percent": (len(set(tokens)) / total * 100) if total else 0.0,
            "equal_length_tokens": equal_length,
            "equal_length_ttr_percent": (
                len(set(sample)) / equal_length * 100 if equal_length else 0.0
            ),
        })
    return pd.DataFrame(rows)
