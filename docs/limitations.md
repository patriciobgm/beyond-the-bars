# Limitations and Proposed Improvements

- Manual transcription and bar segmentation introduce judgment. Improve through timestamped double review and an annotation protocol.
- Filipino/Taglish pronunciation varies; suffix rules miss stress, accent, delivery, multisyllabic rhyme, and creative pronunciation. Build an annotated pronunciation lexicon and learn/test thresholds on held-out reviewed bars.
- Internal all-pairs matching over-detects short endings. Add syllable counts, stress constraints, and minimum phonetic length.
- TTR falls with sample size and equal prefixes depend on order. Add moving-average TTR, MTLD, or HD-D while retaining TTR for rubric transparency.
- Exact n-grams miss inflection/paraphrase. Add cautiously evaluated Filipino stemming or character n-grams without destroying original output.
- TF-IDF is lexical, not pragmatic. It misses sarcasm and indirect callbacks. Add manually engineered context tags or a locally trained, documented semantic model only if data and explainability permit.
- Detected candidates are not artistic-quality scores and do not determine a winner.
