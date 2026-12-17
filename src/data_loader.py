"""Configuration and transcript loading with explicit validation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = [
    "sequence_id", "rapper", "round_number", "bar_number", "original_text"
]


class DataValidationError(ValueError):
    """Raised when transcript input violates the documented schema."""


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a UTF-8 JSON configuration file."""
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration not found: {config_path}")
    with config_path.open(encoding="utf-8") as handle:
        return json.load(handle)


def load_transcript(path: str | Path, config: dict[str, Any]) -> pd.DataFrame:
    """Read and validate a transcript, returning chronological rows."""
    transcript_path = Path(path)
    if not transcript_path.exists():
        raise FileNotFoundError(f"Transcript not found: {transcript_path}")
    frame = pd.read_csv(transcript_path, keep_default_na=False)
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise DataValidationError(f"Missing required columns: {', '.join(missing)}")
    if frame.empty:
        raise DataValidationError("Transcript contains no bars.")
    for column in ("sequence_id", "round_number", "bar_number"):
        converted = pd.to_numeric(frame[column], errors="coerce")
        if converted.isna().any() or (converted <= 0).any():
            raise DataValidationError(f"{column} must contain positive integers.")
        if (converted % 1 != 0).any():
            raise DataValidationError(f"{column} must contain integers.")
        frame[column] = converted.astype(int)
    if frame["sequence_id"].duplicated().any():
        raise DataValidationError("sequence_id values must be unique.")
    if not frame["sequence_id"].is_monotonic_increasing:
        raise DataValidationError("Rows must be in increasing chronological sequence_id order.")
    if frame["original_text"].astype(str).str.strip().eq("").any():
        raise DataValidationError("original_text cannot be empty.")
    expected_rappers = {str(config["rapper_a"]), str(config["rapper_b"])}
    actual_rappers = set(frame["rapper"].astype(str))
    if actual_rappers != expected_rappers:
        raise DataValidationError(
            f"Rappers must be exactly {sorted(expected_rappers)}; found {sorted(actual_rappers)}."
        )
    duplicates = frame.duplicated(["rapper", "round_number", "bar_number"])
    if duplicates.any():
        raise DataValidationError("Bar numbers must be unique per rapper and round.")
    for _, group in frame.groupby(["rapper", "round_number"], sort=False):
        bars = group["bar_number"].tolist()
        if bars != list(range(1, len(bars) + 1)):
            raise DataValidationError(
                "bar_number must start at 1 and increase consecutively per rapper/round."
            )
    return frame.reset_index(drop=True)
