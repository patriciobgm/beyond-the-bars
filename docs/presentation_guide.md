# Presentation and Live Demonstration Guide

## 1. Introduction

- Selected battle: **[replace after selection]**
- Rapper A/B background: **[research and cite reliable sources]**
- Selection reason: **[replace with an academic, non-outcome-based reason]**
- Frame the question as linguistic comparison, not winner prediction.

## 2. Data Collection

Explain that verses were personally transcribed from the original video, not downloaded or generated. Show the six CSV fields, one row per bar, timestamps, and global sequence. State how wording and boundaries were replay-checked. Demonstrate an original row beside `normalized_text` and the separate token streams. Difficulties: **[audio quality, overlap, slang, code-switching, segmentation—record only what occurred]**.

## 3. NLP Methodology

Present, in order: normalization/tokenization; Counter vocabulary/frequency; TTR and length caveat; CMU-or-Filipino-suffix rhyme keys; group threshold, U labels, density, and streak; internal word pairs; set/Jaccard overlap; bar-bounded n-grams; TF-IDF/cosine with chronology. Explain why each transparent baseline suits a small academic dataset. Put the formulas from `algorithm_explanation.md` on slides and emphasize heuristic/manual validation boundaries.

## 4. Source Code and Live Demonstration

Before class, activate the environment and run `python -m pytest -q`. During the demo:

1. Show `config/settings.json` and five transcript rows.
2. Run `python main.py --input data/raw/transcript.csv` (or `--demo`, explicitly calling it synthetic).
3. Open `src/preprocessing.py`, `rhyme_detection.py`, and `rebuttal_detection.py` to explain core decisions.
4. Show `preprocessed_bars.csv`, a rhyme table with U labels, and the chronological rebuttal columns.
5. Open HTML output and charts; relate every figure to a table, never only to visual impression.
6. Show `manual_validation.csv`, add one reviewed example after the run, rerun, and explain precision/recall only when sufficient review exists.

Important decisions: no stop-word deletion for endings/n-grams; no cross-bar phrase; no cross-round rhyme group; no response-to-future comparison; graceful empty results; original text unchanged.

## 5. Discussion of Findings

Use the generated findings draft, then replace placeholders only after review. For each major result give the numerical value, exact bar/timestamp, algorithm path, interpretation, and reliability. Required placeholders:

- Finding 1/2/3: **[actual result and interpretation]**
- Three rhyme patterns: **[validated examples]**
- Internal rhyme: **[validated example, if available]**
- Two rebuttal candidates: **[if available; each with genuine/not genuine/uncertain judgment]**

## 6. Validation and Limitations

Show correct, incorrect, missed, uncertain, and not-reviewed labels. Explain TP/FP/FN before precision, recall, and F1. Report no accuracy when annotations are empty or insufficient. Present at least one actual error if observed. Cover accent/delivery, short suffix false positives, TTR length sensitivity, exact n-grams, TF-IDF's lack of intent, and transcription dependence. Proposed improvement: reviewed Filipino/Taglish pronunciation lexicon plus evaluation on held-out annotations.

## 7. Conclusion

State only evidence-supported linguistic differences: **[complete after analysis]**. Reaffirm that the tool characterizes patterns and does not decide a winner.

## Possible professor questions and suggested technical answers

**Why not use an LLM?** The dataset is small and the requirement values reproducibility. These deterministic algorithms expose tokens, keys, thresholds, vectors, and errors; they run offline.

**Why is a detected rhyme only potential?** Filipino/Taglish accent, stress, delivery, and creative pronunciation are not fully encoded. Suffix spelling may agree while sound differs, so listening is ground truth.

**Why retain stop words in some tasks?** Removing a final stop word changes the bar ending; removing an intervening word creates an n-gram the rapper never said. Filtering is therefore limited to vocabulary/frequency.

**How do you prevent future bars from becoming rebuttal sources?** The response loop at index `j` considers only indices `i < j`, then rejects the same rapper. Unit tests verify the sequence relation.

**Does cosine similarity prove rebuttal?** No. It measures normalized lexical-vector alignment. A genuine rebuttal can be indirect and score low; shared generic words can score high.

**Why can TTR mislead?** The chance of seeing a new word decreases as a transcript grows. The tool gives equal-length prefix TTR, but order still matters; MTLD/HD-D are future improvements.

**How is rhyme density calculated?** Count only bars in a group containing at least two distinct bars, divide by all that rapper's bars, multiply by 100. U-labeled singleton bars do not count.

**How do you measure accuracy?** Manually reviewed correct candidates are TP, rejected candidates FP, and annotated misses FN. From these: precision, recall, and F1. No annotations means no accuracy claim.

**What makes the run reproducible?** Versioned input/config, deterministic preprocessing and rules, fixed thresholds, no remote model, CSV intermediate outputs, and automated tests.

**What would you improve first?** Build and double-annotate a Filipino/Taglish pronunciation set, tune thresholds on training annotations, and report evaluation on held-out bars.
