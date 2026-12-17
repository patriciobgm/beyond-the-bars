"""Chronology-constrained TF-IDF potential rebuttal detection."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def detect_potential_rebuttals(
    frame: pd.DataFrame, threshold: float = 0.2
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compare each bar only with earlier bars performed by the opponent.

    Returns thresholded candidates and a labeled all-pairs similarity matrix.
    Shared terms are terms with non-zero TF-IDF weight in both bars, ordered by
    the product of their weights (an interpretable contribution indicator).
    """
    columns = [
        "record_id", "original_rapper", "original_round_number",
        "original_bar_number", "original_bar", "responding_rapper",
        "responding_round_number", "responding_bar_number", "potential_rebuttal_bar",
        "cosine_similarity", "shared_terms", "manual_validation_status",
    ]
    if frame.empty:
        return pd.DataFrame(columns=columns), pd.DataFrame()
    ordered = frame.sort_values("sequence_id").reset_index(drop=True)
    texts = ordered["normalized_text"].fillna("").astype(str).tolist()
    try:
        vectorizer = TfidfVectorizer(
            lowercase=False, token_pattern=r"(?u)\b\w[\w']+\b", ngram_range=(1, 2)
        )
        matrix = vectorizer.fit_transform(texts)
    except ValueError:
        labels = [f"{row.rapper} R{row.round_number}B{row.bar_number}"
                  for row in ordered.itertuples()]
        return pd.DataFrame(columns=columns), pd.DataFrame(0.0, index=labels, columns=labels)
    similarities = cosine_similarity(matrix)
    labels = [f"{row.rapper} R{row.round_number}B{row.bar_number}"
              for row in ordered.itertuples()]
    heatmap = pd.DataFrame(similarities, index=labels, columns=labels)
    terms = np.asarray(vectorizer.get_feature_names_out())
    candidates: list[dict[str, Any]] = []
    for response_index, response in ordered.iterrows():
        for original_index in range(response_index):
            original = ordered.iloc[original_index]
            if original["rapper"] == response["rapper"]:
                continue
            score = float(similarities[original_index, response_index])
            if score < threshold:
                continue
            first = matrix.getrow(original_index).toarray().ravel()
            second = matrix.getrow(response_index).toarray().ravel()
            shared_indices = np.flatnonzero((first > 0) & (second > 0))
            ranked = sorted(shared_indices, key=lambda idx: first[idx] * second[idx], reverse=True)
            shared = [str(terms[index]) for index in ranked[:10]]
            candidates.append({
                "record_id": f"rebuttal-{int(original['sequence_id'])}-{int(response['sequence_id'])}",
                "original_rapper": original["rapper"],
                "original_round_number": int(original["round_number"]),
                "original_bar_number": int(original["bar_number"]),
                "original_bar": original["original_text"],
                "responding_rapper": response["rapper"],
                "responding_round_number": int(response["round_number"]),
                "responding_bar_number": int(response["bar_number"]),
                "potential_rebuttal_bar": response["original_text"],
                "cosine_similarity": round(score, 4),
                "shared_terms": ", ".join(shared),
                "manual_validation_status": "Not Reviewed",
            })
    candidates.sort(key=lambda item: item["cosine_similarity"], reverse=True)
    return pd.DataFrame(candidates, columns=columns), heatmap
