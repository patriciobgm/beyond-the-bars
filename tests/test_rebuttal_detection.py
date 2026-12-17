from src.rebuttal_detection import detect_potential_rebuttals


def test_rebuttals_are_opponent_and_chronological(processed_frame):
    candidates, heatmap = detect_potential_rebuttals(processed_frame, threshold=0.05)
    sequence = {(row.rapper, row.round_number, row.bar_number): row.sequence_id
                for row in processed_frame.itertuples()}
    assert not candidates.empty
    for row in candidates.itertuples():
        assert row.original_rapper != row.responding_rapper
        assert sequence[(row.original_rapper, row.original_round_number, row.original_bar_number)] < sequence[(row.responding_rapper, row.responding_round_number, row.responding_bar_number)]
    assert heatmap.shape == (4, 4)


def test_empty_vocabulary_is_graceful(processed_frame):
    frame = processed_frame.iloc[[0]].copy(); frame["normalized_text"] = "x"
    candidates, heatmap = detect_potential_rebuttals(frame)
    assert candidates.empty
    assert heatmap.shape == (1, 1)
