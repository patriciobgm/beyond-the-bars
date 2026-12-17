# Methodology

## Research design

This is a descriptive comparative NLP study, not a battle judging system. The unit of analysis is one researcher-segmented bar. Analyses are reported per rapper and, for rhyme grouping, independently per rapper and round.

## Reproducible flow

1. The researcher transcribes the original video and validates wording, speaker, boundary, round, sequence, and optional timestamp.
2. Input validation rejects schema, identity, chronology, numbering, and empty-text problems.
3. NFKC/lowercase/tokenization creates separate unfiltered and stop-word-filtered streams while retaining original text.
4. Deterministic modules calculate vocabulary, frequencies, TTR, rhymes, density, internal pairs, streaks, overlap, n-grams, and potential rebuttals.
5. CSV tables and charts expose intermediate results. JSON summarizes machine-readable metrics; HTML consolidates outputs.
6. The researcher listens again and records correct, incorrect, missed, uncertain, or unreviewed detections. Accuracy is calculated only if reviews exist.
7. Automatically calculated observations are separated from contextual researcher interpretations.

## Metric definitions

Vocabulary tokens exclude configured stop words. Total words is token count; unique words is type count. A distinct repeated word has count ≥2; repeated occurrences exclude the first occurrence. TTR is `types/tokens × 100`. Rhyme density is the percentage of bars in a detected group of two or more bars. Jaccard is intersection size divided by union size. TF-IDF cosine similarity is the normalized dot product of vectorized bars.

## Quality controls

The project stores raw and processed representations separately, bounds n-grams to bars, bounds rhyme groups to rapper/round, and bounds rebuttal comparison to earlier opponent material. Fixed algorithms make runs reproducible. Unit tests cover formulas, boundaries, chronology, empty validation, and empty-vector handling. Human listening remains the decisive validation method.
