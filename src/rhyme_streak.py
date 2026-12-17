"""Consecutive end-rhyme streak analysis."""

from __future__ import annotations

import pandas as pd


def longest_rhyme_streaks(rhymes: pd.DataFrame) -> pd.DataFrame:
    """Find each rapper's longest same-group run without crossing rounds."""
    best: dict[str, dict] = {}
    for (rapper, round_number), group in rhymes.groupby(
        ["rapper", "round_number"], sort=False
    ):
        records = group.sort_values("bar_number").to_dict("records")
        start = 0
        for index in range(len(records) + 1):
            boundary = (
                index == len(records)
                or records[index]["rhyme_group"] != records[start]["rhyme_group"]
            )
            if boundary:
                run = records[start:index]
                label = records[start]["rhyme_group"] if run else ""
                length = len(run) if label and not label.startswith("U") else 0
                if length > best.get(str(rapper), {}).get("longest_rhyme_streak", 0):
                    best[str(rapper)] = {
                        "rapper": rapper, "longest_rhyme_streak": length,
                        "rhyme_group": label, "round_number": int(round_number),
                        "starting_bar": int(run[0]["bar_number"]),
                        "ending_bar": int(run[-1]["bar_number"]),
                        "original_bars": " | ".join(item["original_bar"] for item in run),
                    }
                start = index
        best.setdefault(str(rapper), {
            "rapper": rapper, "longest_rhyme_streak": 0, "rhyme_group": "",
            "round_number": None, "starting_bar": None, "ending_bar": None,
            "original_bars": "",
        })
    return pd.DataFrame(best.values())
