from src.rhyme_density import rhyme_density
from src.rhyme_detection import RhymeSettings, detect_rhyme_schemes, rhyme_similarity
from src.rhyme_streak import longest_rhyme_streaks


def test_filipino_ending_and_groups(processed_frame):
    settings = RhymeSettings(use_cmudict=False, minimum_score=.67)
    assert rhyme_similarity("galaw", "sayaw", settings)[0] >= .67
    result = detect_rhyme_schemes(processed_frame, settings)
    a = result[result["rapper"] == "A"]
    assert a["rhyme_group"].tolist() == ["A", "A"]
    assert rhyme_density(result).set_index("rapper").loc["A", "rhyme_density_percent"] == 100
    assert longest_rhyme_streaks(result).set_index("rapper").loc["A", "longest_rhyme_streak"] == 2


def test_rounds_are_independent(processed_frame):
    extra = processed_frame.iloc[[1]].copy()
    extra["sequence_id"] = 5; extra["round_number"] = 2; extra["bar_number"] = 1
    import pandas as pd
    result = detect_rhyme_schemes(pd.concat([processed_frame, extra]), RhymeSettings(use_cmudict=False))
    assert result.iloc[-1]["rhyme_group"].startswith("U")
