"""Shared deterministic test transcript."""

import pandas as pd
import pytest

from src.preprocessing import preprocess_transcript


@pytest.fixture
def processed_frame():
    raw = pd.DataFrame([
        {"sequence_id": 1, "rapper": "A", "round_number": 1, "bar_number": 1, "original_text": "Dala ang ilaw, tanaw ang galaw"},
        {"sequence_id": 2, "rapper": "A", "round_number": 1, "bar_number": 2, "original_text": "Maliwanag ang sayaw"},
        {"sequence_id": 3, "rapper": "B", "round_number": 1, "bar_number": 1, "original_text": "Nakita ang ilaw at galaw"},
        {"sequence_id": 4, "rapper": "B", "round_number": 1, "bar_number": 2, "original_text": "Tugon sa ilaw mong tanaw"},
    ])
    return preprocess_transcript(raw, {"ang", "at", "sa"})
