"""Rhyme-density metrics."""

from __future__ import annotations

import pandas as pd


def rhyme_density(rhymes: pd.DataFrame) -> pd.DataFrame:
    """Percentage of bars in non-singleton (non-U) rhyme groups."""
    rows = []
    for rapper, group in rhymes.groupby("rapper", sort=False):
        matched = int((~group["rhyme_group"].str.startswith("U")).sum())
        total = len(group)
        rows.append({
            "rapper": rapper, "rhyming_bars": matched, "total_bars": total,
            "rhyme_density_percent": matched / total * 100 if total else 0.0,
        })
    return pd.DataFrame(rows)
