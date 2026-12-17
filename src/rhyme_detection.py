"""Explainable heuristic end-rhyme detection for Filipino, English, and Taglish."""

from __future__ import annotations

import re
import string
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any

import pandas as pd

from .preprocessing import tokenize

VOWELS = "aeiou"


@dataclass(frozen=True)
class RhymeSettings:
    """Controls suffix-key length and acceptance threshold."""

    suffix_length: int = 3
    minimum_score: float = 0.67
    near_rhyme_score: float = 0.60
    use_cmudict: bool = True

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "RhymeSettings":
        return cls(
            suffix_length=int(values.get("suffix_length", 3)),
            minimum_score=float(values.get("minimum_score", 0.67)),
            near_rhyme_score=float(values.get("near_rhyme_score", 0.60)),
            use_cmudict=bool(values.get("use_cmudict", True)),
        )


def normalize_ending(word: str) -> str:
    """Keep lowercase alphabetic Unicode characters and normalize apostrophes."""
    return "".join(char for char in word.lower() if char.isalpha())


def _cmu_rhyme_part(word: str) -> str | None:
    """Return phonemes from the final stressed vowel when local CMU data exists."""
    try:
        from nltk.corpus import cmudict
        pronunciations = cmudict.dict().get(word.lower(), [])
    except LookupError:
        return None
    if not pronunciations:
        return None
    phonemes = pronunciations[0]
    stressed = [index for index, phone in enumerate(phonemes) if re.search(r"[12]$", phone)]
    start = stressed[-1] if stressed else max(0, len(phonemes) - 2)
    return "-".join(re.sub(r"\d", "", phone) for phone in phonemes[start:])


def rhyme_key(word: str, settings: RhymeSettings) -> str:
    """Build a pronunciation key or Filipino-aware final-vowel suffix key."""
    normalized = normalize_ending(word)
    if settings.use_cmudict and normalized.isascii():
        pronunciation = _cmu_rhyme_part(normalized)
        if pronunciation:
            return f"cmu:{pronunciation}"
    vowel_positions = [index for index, char in enumerate(normalized) if char in VOWELS]
    if vowel_positions:
        # Filipino syllables are relatively transparent: retain the last vowel
        # nucleus and following consonants, with extra context for very short keys.
        start = vowel_positions[-1]
        key = normalized[start:]
        if len(key) < settings.suffix_length and len(vowel_positions) >= 2:
            key = normalized[vowel_positions[-2]:]
    else:
        key = normalized[-settings.suffix_length:]
    return f"orth:{key[-max(settings.suffix_length, len(key)):]}"


def rhyme_similarity(word_a: str, word_b: str, settings: RhymeSettings) -> tuple[float, str]:
    """Score two endings from 0 to 1 and return a representative key."""
    first, second = normalize_ending(word_a), normalize_ending(word_b)
    if not first or not second:
        return 0.0, ""
    key_a, key_b = rhyme_key(first, settings), rhyme_key(second, settings)
    if key_a.startswith("cmu:") and key_b.startswith("cmu:"):
        score = SequenceMatcher(None, key_a[4:], key_b[4:]).ratio()
    else:
        suffix_a = key_a.split(":", 1)[-1]
        suffix_b = key_b.split(":", 1)[-1]
        score = SequenceMatcher(None, suffix_a, suffix_b).ratio()
        if suffix_a == suffix_b:
            score = 1.0
        elif first[-2:] == second[-2:]:
            score = max(score, 0.8)
        elif first[-1:] == second[-1:] and first[-1:] in VOWELS:
            score = max(score, settings.near_rhyme_score)
    return round(min(score, 1.0), 3), key_a


def _label(index: int) -> str:
    """Spreadsheet-like A..Z, AA.. labels."""
    label = ""
    while True:
        index, remainder = divmod(index, 26)
        label = string.ascii_uppercase[remainder] + label
        if index == 0:
            return label
        index -= 1


def detect_rhyme_schemes(frame: pd.DataFrame, settings: RhymeSettings) -> pd.DataFrame:
    """Assign end-rhyme groups independently for each rapper and round.

    Labels beginning with U are unmatched singleton endings. Alphabetic groups
    contain at least two distinct bars linked to a prior ending at the threshold.
    """
    output = []
    for (rapper, round_number), group in frame.groupby(
        ["rapper", "round_number"], sort=False
    ):
        endings = []
        for _, row in group.sort_values("bar_number").iterrows():
            tokens = tokenize(row["original_text"])
            endings.append(tokens[-1] if tokens else "")
        components: list[list[int]] = []
        scores = [0.0] * len(endings)
        for index, ending in enumerate(endings):
            best_component = None
            best_score = 0.0
            for component_index, members in enumerate(components):
                candidate_score = max(
                    rhyme_similarity(ending, endings[member], settings)[0] for member in members
                )
                if candidate_score > best_score:
                    best_score, best_component = candidate_score, component_index
            if best_component is not None and best_score >= settings.minimum_score:
                components[best_component].append(index)
                scores[index] = best_score
                for member in components[best_component]:
                    scores[member] = max(scores[member], best_score)
            else:
                components.append([index])
        labels: dict[int, str] = {}
        matched_number = 0
        unmatched_number = 0
        for members in components:
            if len(members) >= 2:
                label = _label(matched_number)
                matched_number += 1
            else:
                unmatched_number += 1
                label = f"U{unmatched_number}"
            labels.update({member: label for member in members})
        for position, (_, row) in enumerate(group.sort_values("bar_number").iterrows()):
            output.append({
                "record_id": f"rhyme-{row['sequence_id']}",
                "rapper": rapper, "round_number": int(round_number),
                "bar_number": int(row["bar_number"]), "original_bar": row["original_text"],
                "ending_word": endings[position],
                "rhyme_key": rhyme_key(endings[position], settings),
                "rhyme_group": labels[position], "match_score": scores[position],
            })
    return pd.DataFrame(output)
