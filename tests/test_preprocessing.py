from src.preprocessing import normalize_text, tokenize, preprocess_transcript
import pandas as pd


def test_unicode_whitespace_and_contraction_preserved():
    assert normalize_text("  CODE  ko’y  OK ") == "code ko'y ok"
    assert tokenize("Code ko'y OK!") == ["code", "ko'y", "ok"]


def test_separate_token_streams_keep_rhyme_stopword():
    frame = pd.DataFrame([{"original_text": "Lakas ng TULA"}])
    result = preprocess_transcript(frame, {"ng"})
    assert result.iloc[0]["vocabulary_tokens"] == ["lakas", "tula"]
    assert result.iloc[0]["rhyme_tokens"] == ["lakas", "ng", "tula"]
