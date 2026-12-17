# Algorithm Explanations

## 1. Preprocessing

**Purpose and choice.** Standardize comparable forms with small, inspectable rules suitable for Filipino/English/Taglish. Example `"  Code ko’y OK! "` becomes normalized `"code ko'y ok!"` and tokens `[code, ko'y, ok]`. NFKC normalization runs first, followed by lowercase, whitespace folding, and a Unicode regex that retains internal apostrophes. Vocabulary/frequency copies remove loaded stop words; rhyme, rebuttal, and phrase copies retain original tokens. Output is one processed row per original bar. Limitation: regex tokenization does not perform Filipino morphology or semantic normalization.

## 2. Vocabulary and word frequency

Flatten each rapper's content-token bars. `Counter` makes word counts visible. Total tokens, set size, repeated-type count, excess repeated occurrences, and token mean per bar follow directly. The frequency table sorts `Counter.most_common(N)`. Stop words can be included by configuration. Example `[lakas,lakas,tula]` gives 3 total, 2 unique, 1 repeated type, and 1 repeated occurrence. Limitation: inflected variants remain distinct.

## 3. Lexical diversity

`TTR = |unique tokens| / |tokens| × 100`. A 40/50 vocabulary yields 80%. It was chosen for transparency and classroom interpretability. The tool also truncates each rapper's stream to the shorter token length and recalculates. TTR depends strongly on length and the equal-prefix result depends on performance order; neither alone measures writing quality.

## 4. End-rhyme scheme

The final unfiltered token of every bar is normalized. If optional CMU data contains an English word, phonemes from the final stressed vowel form its key. Otherwise the algorithm starts at the final Filipino vowel nucleus (with added context for a very short key). Pair scores use `SequenceMatcher` on keys plus explicit last-two-letter/final-vowel near-rhyme rules. Each ending joins the best previous component only when the configured threshold is met. Groups of at least two receive A, B, …; singleton endings receive U1, U2, … . Processing resets for every rapper/round. Example `galaw/sayaw` share an `aw`-centered ending and may become A/A. Output records bar, ending, key, label, and score. Spelling similarity does not guarantee a phonetic rhyme, and pronunciation/delivery can defeat the heuristic.

## 5. Rhyme density and streak

`density = non-U bars / all bars × 100`. A/A/U has 2/3 or 66.67%. A streak scans sorted bars and retains the longest adjacent run with one non-U label; it resets at every round. Output includes group, bounds, and original bars. A non-consecutive repeated group does not form one streak.

## 6. Potential internal rhyme

For each bar, compare every `(i,j)` pair where `i<j`; identical word strings are repetitions and excluded. The same rhyme scorer accepts candidates, preserving one-based positions. Example `tanaw ... galaw` may match. This quadratic method is clear and adequate for short bars, but short/common endings can create false positives and all rows require listening-based review.

## 7. Vocabulary overlap

Create content-word sets A and B. Report `A∩B`, `A-B`, `B-A`, counts, and `J=|A∩B|/|A∪B|`; an empty union safely gives zero. Set comparison was selected because it is deterministic and easy to explain. It ignores frequency and meaning.

## 8. N-grams

Slide windows of size two and three over each bar's unfiltered tokens. Windows reset at each row, so they never cross a bar or round. Keeping stop words prevents artificial adjacency. Counters provide ranks; set comparison identifies shared phrases and rapper-unique repeated phrases. Limitation: exact matching misses paraphrases and spelling variants.

## 9. Potential rebuttals

Fit scikit-learn `TfidfVectorizer` to all normalized bars using unigrams/bigrams. TF-IDF increases weight for locally present, corpus-rare terms. `cosine(a,b)=a·b/(||a||||b||)`. For each response at sequence position `j`, compare only opponent rows `i<j`, retain scores at the configured threshold, and rank them. Terms with nonzero weight in both bars are ordered by weight-product as an explanation. Empty vocabularies return an empty result instead of failing. Similarity cannot prove a rebuttal: intent, sarcasm, indirect references, wordplay, timing, and delivery need manual contextual judgment.

## 10. Validation

The researcher links reviews to record IDs or adds a missed row. Correct algorithm detections count as TP, incorrect ones FP, and missed detections FN. `precision=TP/(TP+FP)`, `recall=TP/(TP+FN)`, and `F1=2PR/(P+R)`. Uncertain/not-reviewed rows are excluded. Empty review files yield empty metrics—never fabricated accuracy.
