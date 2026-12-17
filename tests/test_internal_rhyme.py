from src.internal_rhyme import detect_internal_rhymes
from src.rhyme_detection import RhymeSettings


def test_internal_rhyme_positions_and_no_identical(processed_frame):
    result = detect_internal_rhymes(processed_frame, RhymeSettings(use_cmudict=False))
    match = result[(result.word_1 == "tanaw") & (result.word_2 == "galaw")].iloc[0]
    assert match.word_1_position < match.word_2_position
    assert not (result.word_1 == result.word_2).any()
