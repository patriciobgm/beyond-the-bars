import pandas as pd
from src.validation import validation_metrics


def test_validation_metrics_and_empty_data():
    frame = pd.DataFrame({
        "detection_type": ["rhyme", "rhyme", "rhyme", "rhyme"],
        "validation_label": ["Correct Detection", "Correct Detection", "Incorrect Detection", "Missed Detection"],
    })
    row = validation_metrics(frame).iloc[0]
    assert row.true_positives == 2 and row.false_positives == 1 and row.false_negatives == 1
    assert round(row.f1_score, 3) == .667
    assert validation_metrics(pd.DataFrame()).empty
