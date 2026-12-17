"""Set-based vocabulary overlap."""

from __future__ import annotations

from typing import Any

import pandas as pd


def vocabulary_overlap(frame: pd.DataFrame, rapper_a: str, rapper_b: str) -> dict[str, Any]:
    """Return shared/exclusive sets and Jaccard coefficient."""
    vocabularies = {}
    for rapper in (rapper_a, rapper_b):
        group = frame[frame["rapper"] == rapper]
        vocabularies[rapper] = {
            token for values in group["vocabulary_tokens"] for token in values
        }
    first, second = vocabularies[rapper_a], vocabularies[rapper_b]
    shared = first & second
    union = first | second
    return {
        "rapper_a": rapper_a,
        "rapper_b": rapper_b,
        "shared_words": sorted(shared),
        "rapper_a_exclusive": sorted(first - second),
        "rapper_b_exclusive": sorted(second - first),
        "shared_count": len(shared),
        "union_count": len(union),
        "jaccard_similarity": len(shared) / len(union) if union else 0.0,
    }
