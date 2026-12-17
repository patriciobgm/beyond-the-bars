from src.ngram_analysis import analyze_ngrams


def test_ngrams_do_not_cross_bars_or_remove_stopwords(processed_frame):
    result, comparison = analyze_ngrams(processed_frame)
    phrases = set(result.phrase)
    assert "dala ang" in phrases
    assert "galaw maliwanag" not in phrases
    assert "2" in comparison["shared"]
