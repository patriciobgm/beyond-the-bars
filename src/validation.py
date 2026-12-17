"""Manual review schema and optional accuracy calculations."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

VALID_LABELS = {
    "Correct Detection", "Incorrect Detection", "Missed Detection",
    "Uncertain", "Not Reviewed",
}
VALIDATION_COLUMNS = [
    "validation_id", "detection_type", "algorithm_record_id", "rapper",
    "round_number", "bar_number", "related_round_number", "related_bar_number",
    "validation_label", "researcher_observation", "researcher_explanation",
    "manually_added",
]


def load_validation(path: str | Path) -> pd.DataFrame:
    """Load reviews and validate labels; an empty template is valid."""
    validation_path = Path(path)
    if not validation_path.exists():
        return pd.DataFrame(columns=VALIDATION_COLUMNS)
    frame = pd.read_csv(validation_path, keep_default_na=False)
    missing = set(VALIDATION_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Validation file missing columns: {sorted(missing)}")
    invalid = set(frame["validation_label"]) - VALID_LABELS
    if invalid:
        raise ValueError(f"Unknown validation labels: {sorted(invalid)}")
    return frame


def validation_metrics(validation: pd.DataFrame) -> pd.DataFrame:
    """Calculate TP/FP/FN and precision/recall/F1 by detection type.

    Correct algorithm detections are TP, incorrect detections FP, and manually
    documented missed detections FN. Uncertain/unreviewed rows are excluded.
    """
    rows = []
    if validation.empty:
        return pd.DataFrame(columns=[
            "detection_type", "true_positives", "false_positives", "false_negatives",
            "precision", "recall", "f1_score", "reviewed_count",
        ])
    for detection_type, group in validation.groupby("detection_type", sort=False):
        labels = group["validation_label"]
        tp = int((labels == "Correct Detection").sum())
        fp = int((labels == "Incorrect Detection").sum())
        fn = int((labels == "Missed Detection").sum())
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        rows.append({
            "detection_type": detection_type, "true_positives": tp,
            "false_positives": fp, "false_negatives": fn,
            "precision": precision, "recall": recall,
            "f1_score": 2 * precision * recall / (precision + recall)
            if precision + recall else 0.0,
            "reviewed_count": tp + fp + fn,
        })
    return pd.DataFrame(rows)
