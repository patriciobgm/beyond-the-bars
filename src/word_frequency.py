"""Word frequency analysis based on collections.Counter."""

from __future__ import annotations

from collections import Counter

import pandas as pd


def word_frequencies(
    frame: pd.DataFrame, top_n: int = 20, include_stopwords: bool = False
) -> pd.DataFrame:
    """Return ranked word frequencies per rapper."""
    column = "all_tokens" if include_stopwords else "frequency_tokens"
    rows = []
    for rapper, group in frame.groupby("rapper", sort=False):
        counts = Counter(token for tokens in group[column] for token in tokens)
        for rank, (word, count) in enumerate(counts.most_common(top_n), start=1):
            rows.append({"rapper": rapper, "rank": rank, "word": word, "count": count})
    return pd.DataFrame(rows, columns=["rapper", "rank", "word", "count"])
