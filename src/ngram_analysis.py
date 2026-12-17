"""Bar-bounded bigram and trigram analysis."""

from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd


def _bar_ngrams(tokens: list[str], size: int) -> list[tuple[str, ...]]:
    return [tuple(tokens[index:index + size]) for index in range(len(tokens) - size + 1)]


def analyze_ngrams(frame: pd.DataFrame, top_n: int = 20) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Extract n-grams within bars using unfiltered tokens to preserve phrases."""
    counters: dict[str, dict[int, Counter[tuple[str, ...]]]] = {}
    rows = []
    for rapper, group in frame.groupby("rapper", sort=False):
        counters[str(rapper)] = {}
        for size in (2, 3):
            counter: Counter[tuple[str, ...]] = Counter()
            for tokens in group["all_tokens"]:
                counter.update(_bar_ngrams(tokens, size))
            counters[str(rapper)][size] = counter
            for rank, (phrase, count) in enumerate(counter.most_common(top_n), start=1):
                rows.append({
                    "rapper": rapper, "n": size, "rank": rank,
                    "phrase": " ".join(phrase), "count": count,
                })
    rappers = list(counters)
    comparison: dict[str, Any] = {"shared": {}, "unique_repeated": {}}
    for size in (2, 3):
        sets = [set(counters[rapper][size]) for rapper in rappers]
        shared = set.intersection(*sets) if sets else set()
        comparison["shared"][str(size)] = sorted(" ".join(item) for item in shared)
        for rapper in rappers:
            others = set().union(*[
                set(counters[other][size]) for other in rappers if other != rapper
            ])
            unique = [item for item, count in counters[rapper][size].items()
                      if count >= 2 and item not in others]
            comparison["unique_repeated"].setdefault(rapper, {})[str(size)] = sorted(
                " ".join(item) for item in unique
            )
    columns = ["rapper", "n", "rank", "phrase", "count"]
    return pd.DataFrame(rows, columns=columns), comparison
