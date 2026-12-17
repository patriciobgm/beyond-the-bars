# Beyond the Bars: FlipTop Battle Analysis Using NLP

An explainable, offline Python 3.12 research tool for comparing two rappers' vocabulary, frequency, lexical diversity, rhyme candidates, phrases, and potential rebuttals. It does **not** choose a winner. It accepts only a researcher-created transcript. The included sample is synthetic and is never represented as a real FlipTop verse.

## Objectives and features

The pipeline preserves original bars and chronological order while producing separate analysis tokens. It implements vocabulary metrics, Counter-based word frequency, type-token ratio (including equal-length TTR), heuristic end and internal rhyme detection, rhyme density and streaks, vocabulary/Jaccard overlap, bar-bounded bigrams/trigrams, and chronology-constrained TF-IDF potential rebuttals. It exports CSV, JSON, PNG, HTML, and Markdown. Manual review supports correct, incorrect, missed, uncertain, and unreviewed labels.

Technology: Python 3.12, NLTK, Pandas, NumPy, scikit-learn, Matplotlib, Seaborn, Jupyter, and Pytest. No API, LLM, proprietary service, or network connection is required at runtime. NLTK CMU pronunciation data is optional; a documented suffix fallback is always available.

## Project structure

```text
config/                     settings.json
data/raw/                   blank transcript template
data/sample/                clearly labeled synthetic data
data/validation/            researcher review sheet
data/stopwords/             editable Filipino/English lists
src/                        one reusable module per analysis + pipeline
notebooks/                  step-by-step reusable-code demonstration
outputs/{charts,tables,reports}/ generated artifacts
tests/                      algorithm and edge-case tests
docs/                       methodology, collection, findings, presentation
main.py                     CLI entry point
```

## Installation (Windows and macOS)

Install Python 3.12, open a terminal in this directory, then:

```bash
python -m venv .venv
```

macOS:

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Optional English pronunciation support (the fallback works without it):

```bash
python -m nltk.downloader cmudict
```

## Preparing a transcript

Copy `data/raw/transcript_template.csv` to `data/raw/transcript.csv`. Manually transcribe at least one complete round per rapper from the original video. Keep one performed bar per row, exact wording, bar boundaries, and global performance order. `sequence_id` must be unique/increasing; `bar_number` starts at 1 and is consecutive for each rapper/round. Do not copy an existing online transcript. See `docs/data_collection_guide.md`.

Edit `config/settings.json`: battle title, exact rapper names (which must match the CSV), original URL, selection reason, similarity threshold, rhyme settings, display limit, frequency stop-word choice, and colors. The sample names are placeholders.

## Execution

Synthetic demonstration:

```bash
python main.py --demo
```

Real researcher transcript:

```bash
python main.py --input data/raw/transcript.csv
```

Custom configuration:

```bash
python main.py --input data/raw/transcript.csv --config config/settings.json
```

The CLI validates columns, names, positive integers, chronology, text, duplicate bars, and consecutive per-round numbering. Errors produce a readable message and exit code 2. Progress is printed for each stage. Results appear in `outputs/tables`, `outputs/charts`, and `outputs/reports`.

Run tests and notebook:

```bash
python -m pytest -q
jupyter notebook notebooks/battle_analysis.ipynb
```

## Algorithms in brief

- **Preprocessing:** NFKC Unicode → lowercase → whitespace normalization → regex tokenization. Apostrophe contractions survive. Stop words are removed only from vocabulary/frequency streams, never rhyme endings or n-gram phrases.
- **Vocabulary:** total words is the content-token count; unique words is set size; distinct repeated words have frequency ≥2; repeated occurrences are `sum(max(count-1, 0))`; mean is words/bars.
- **TTR:** `unique / total × 100`. TTR normally falls as text length grows, so equal-length prefixes are included; they still depend on ordering and sample choice.
- **Rhyme:** the final token gets a local CMU stressed-phoneme key when available, otherwise a Filipino-aware final-vowel/suffix key. Similarity uses transparent suffix sequence matching and configurable thresholds. Alphabetic groups have at least two bars; `U#` means unmatched. Spelling similarity is not proof of phonetic rhyme.
- **Rhyme density:** `bars in non-singleton rhyme groups / all bars × 100`. Streaks count adjacent same-group bars and reset by round.
- **Internal rhyme:** all distinct-position word pairs within a bar are scored; identical repeated words are excluded and positions retained. Output always says potential until manually reviewed.
- **Overlap:** intersection, rapper-exclusive sets, and `Jaccard = |intersection| / |union|`.
- **N-grams:** contiguous bigrams/trigrams are created within each original bar using unfiltered tokens, so no phrases cross bars or arise from stop-word removal.
- **Rebuttals:** unigram/bigram TF-IDF vectors and cosine similarity compare each response only with earlier opponent bars. Shared weighted terms explain candidates. Similarity is not proof: sarcasm, delivery, indirect reference, and wordplay are poorly represented.
- **Validation:** reviewed correct detections are TP, incorrect detections FP, and documented misses FN. `precision=TP/(TP+FP)`, `recall=TP/(TP+FN)`, and harmonic-mean F1 are calculated only from supplied reviews.

Full step-by-step inputs, rationale, processing, outputs, formulas, and caveats are in `docs/algorithm_explanation.md` and `docs/methodology.md`.

## Known limitations

Heuristic rhyme keys do not model accent, delivery, creative pronunciation, stress for every Filipino/Taglish word, or full multisyllabic rhyme. Pairwise internal-rhyme detection can over-detect short suffixes. TTR is length-sensitive. TF-IDF ignores intent and much context. Manual transcription and bar segmentation affect every result. These outputs are candidates for researcher listening-based validation, never objective claims about artistic quality or battle outcome.

## Academic workflow and rubric

The collection guide supports the transcription criterion; modular source and tests expose NLP implementation; exports and manual review support accuracy; the findings template requires evidence, interpretation, and reliability; algorithm and presentation guides support source-code understanding and oral defense; limitations include proposed improvements. The researcher remains responsible for lawful manual transcription, timestamps, validation, three substantive discoveries, contextual interpretation, and final presentation claims.
