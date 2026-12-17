from src.lexical_diversity import lexical_diversity
from src.vocabulary import vocabulary_metrics


def test_vocabulary_formulas(processed_frame):
    metrics = vocabulary_metrics(processed_frame).set_index("rapper")
    assert metrics.loc["A", "total_bars"] == 2
    assert metrics.loc["A", "total_words"] == 6
    assert metrics.loc["A", "unique_words"] == 6
    assert metrics.loc["A", "average_words_per_bar"] == 3


def test_ttr_is_percentage(processed_frame):
    result = lexical_diversity(processed_frame).set_index("rapper")
    assert result.loc["A", "ttr_percent"] == 100.0
    assert result.loc["A", "equal_length_tokens"] == 6
