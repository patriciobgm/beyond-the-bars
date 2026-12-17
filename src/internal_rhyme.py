"""Potential internal rhyme detection with positions."""

from __future__ import annotations

import pandas as pd

from .rhyme_detection import RhymeSettings, rhyme_key, rhyme_similarity


def detect_internal_rhymes(frame: pd.DataFrame, settings: RhymeSettings) -> pd.DataFrame:
    """Compare distinct token pairs in each bar; identical repetitions are excluded."""
    rows = []
    for _, bar in frame.iterrows():
        tokens = bar["rhyme_tokens"]
        for first_index in range(len(tokens)):
            for second_index in range(first_index + 1, len(tokens)):
                if tokens[first_index] == tokens[second_index]:
                    continue
                score, key = rhyme_similarity(
                    tokens[first_index], tokens[second_index], settings
                )
                if score >= settings.minimum_score:
                    rows.append({
                        "record_id": f"internal-{bar['sequence_id']}-{first_index}-{second_index}",
                        "rapper": bar["rapper"], "round_number": int(bar["round_number"]),
                        "bar_number": int(bar["bar_number"]),
                        "word_1": tokens[first_index], "word_1_position": first_index + 1,
                        "word_2": tokens[second_index], "word_2_position": second_index + 1,
                        "rhyme_key": key or rhyme_key(tokens[first_index], settings),
                        "match_score": score, "original_bar": bar["original_text"],
                    })
    columns = ["record_id", "rapper", "round_number", "bar_number", "word_1",
               "word_1_position", "word_2", "word_2_position", "rhyme_key",
               "match_score", "original_bar"]
    return pd.DataFrame(rows, columns=columns)
