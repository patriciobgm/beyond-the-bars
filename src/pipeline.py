"""End-to-end orchestration without hiding individual analytical steps."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

import pandas as pd

from .data_loader import load_config, load_transcript
from .internal_rhyme import detect_internal_rhymes
from .lexical_diversity import lexical_diversity
from .ngram_analysis import analyze_ngrams
from .preprocessing import load_stopwords, preprocess_transcript
from .rebuttal_detection import detect_potential_rebuttals
from .report_generator import write_reports
from .rhyme_density import rhyme_density
from .rhyme_detection import RhymeSettings, detect_rhyme_schemes
from .rhyme_streak import longest_rhyme_streaks
from .validation import load_validation, validation_metrics
from .visualization import generate_visualizations
from .vocabulary import vocabulary_metrics
from .vocabulary_overlap import vocabulary_overlap
from .word_frequency import word_frequencies


def run_pipeline(
    input_path: str | Path, config_path: str | Path, project_root: str | Path,
    synthetic: bool = False, progress: Callable[[str], None] = print,
) -> dict[str, Any]:
    """Execute every analysis and export tables, charts, and reports."""
    root = Path(project_root)
    progress("[1/7] Loading and validating transcript...")
    config = load_config(config_path)
    raw = load_transcript(input_path, config)
    stopwords = load_stopwords([
        root / "data/stopwords/filipino.txt", root / "data/stopwords/english.txt"
    ])
    processed = preprocess_transcript(raw, stopwords)
    progress("[2/7] Calculating vocabulary, frequency, diversity, overlap, and n-grams...")
    metrics = vocabulary_metrics(processed)
    frequencies = word_frequencies(
        processed, int(config.get("top_results", 20)),
        bool(config.get("include_stopwords_in_frequency", False)),
    )
    diversity = lexical_diversity(processed)
    overlap = vocabulary_overlap(processed, config["rapper_a"], config["rapper_b"])
    ngrams, ngram_comparison = analyze_ngrams(processed, int(config.get("top_results", 20)))
    progress("[3/7] Detecting potential end rhymes, internal rhymes, density, and streaks...")
    settings = RhymeSettings.from_dict(config.get("rhyme_settings", {}))
    rhymes = detect_rhyme_schemes(processed, settings)
    density = rhyme_density(rhymes)
    internal = detect_internal_rhymes(processed, settings)
    streaks = longest_rhyme_streaks(rhymes)
    progress("[4/7] Detecting chronology-constrained potential rebuttals...")
    rebuttals, heatmap = detect_potential_rebuttals(
        processed, float(config.get("rebuttal_similarity_threshold", 0.2))
    )
    validation = load_validation(root / "data/validation/manual_validation.csv")
    validation_scores = validation_metrics(validation)
    tables = {
        "preprocessed_bars": processed.drop(columns=[
            "all_tokens", "vocabulary_tokens", "frequency_tokens", "rhyme_tokens", "rebuttal_tokens"
        ]),
        "vocabulary_metrics": metrics, "word_frequencies": frequencies,
        "lexical_diversity": diversity, "rhyme_schemes": rhymes,
        "rhyme_density": density, "potential_internal_rhymes": internal,
        "rhyme_streaks": streaks, "ngrams": ngrams,
        "potential_rebuttals": rebuttals, "validation_metrics": validation_scores,
    }
    progress("[5/7] Exporting detailed CSV tables...")
    table_dir = root / "outputs/tables"; table_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(table_dir / f"{name}.csv", index=False)
    pd.DataFrame({
        "category": ["shared", config["rapper_a"], config["rapper_b"]],
        "words": [" | ".join(overlap["shared_words"]),
                  " | ".join(overlap["rapper_a_exclusive"]),
                  " | ".join(overlap["rapper_b_exclusive"])],
    }).to_csv(table_dir / "vocabulary_overlap.csv", index=False)
    heatmap.to_csv(table_dir / "tfidf_similarity_matrix.csv")
    progress("[6/7] Generating required charts...")
    charts = generate_visualizations(
        metrics, frequencies, diversity, rhymes, density, internal, streaks,
        overlap, ngrams, heatmap, root / "outputs/charts", config.get("colors", {}),
    )
    progress("[7/7] Building JSON, HTML, and Markdown reports...")
    reports = write_reports(
        config, tables, overlap, ngram_comparison, charts,
        root / "outputs/reports", synthetic,
    )
    progress("Analysis complete.")
    return {"config": config, "tables": tables, "overlap": overlap,
            "charts": charts, "reports": reports, "heatmap": heatmap}
