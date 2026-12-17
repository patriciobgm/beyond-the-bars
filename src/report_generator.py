"""Consolidated HTML, JSON, and research-findings report generation."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

import pandas as pd


def _records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    return json.loads(frame.to_json(orient="records"))


def write_reports(
    config: dict[str, Any], tables: dict[str, pd.DataFrame],
    overlap: dict[str, Any], ngram_comparison: dict[str, Any],
    chart_paths: list[Path], output_dir: str | Path, synthetic: bool,
) -> dict[str, Path]:
    """Write machine-readable summary, HTML report, and cautious findings draft."""
    directory = Path(output_dir); directory.mkdir(parents=True, exist_ok=True)
    summary = {
        "metadata": {
            "battle_title": config["battle_title"], "rapper_a": config["rapper_a"],
            "rapper_b": config["rapper_b"], "synthetic_demo_data": synthetic,
            "warning": "Synthetic development data; not an actual FlipTop transcript."
            if synthetic else "Results depend on researcher-prepared transcript accuracy.",
        },
        "vocabulary_metrics": _records(tables["vocabulary_metrics"]),
        "lexical_diversity": _records(tables["lexical_diversity"]),
        "rhyme_density": _records(tables["rhyme_density"]),
        "longest_rhyme_streaks": _records(tables["rhyme_streaks"]),
        "vocabulary_overlap": overlap,
        "ngram_comparison": ngram_comparison,
        "potential_rebuttal_count": len(tables["potential_rebuttals"]),
        "validation_metrics": _records(tables["validation_metrics"]),
    }
    json_path = directory / "analysis_summary.json"
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    warning = summary["metadata"]["warning"]
    sections = []
    for name, frame in tables.items():
        sections.append(f"<h2>{html.escape(name.replace('_', ' ').title())}</h2>{frame.to_html(index=False, escape=True)}")
    images = "".join(
        f'<figure><img src="../charts/{html.escape(path.name)}" alt="{html.escape(path.stem)}"><figcaption>{html.escape(path.stem.replace("_", " ").title())}</figcaption></figure>'
        for path in chart_paths
    )
    html_path = directory / "analysis_report.html"
    html_path.write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Beyond the Bars Analysis</title><style>body{{font-family:Arial,sans-serif;max-width:1200px;margin:2rem auto;line-height:1.5}}.warning{{background:#fff3cd;padding:1rem}}table{{border-collapse:collapse;width:100%;font-size:.85rem}}th,td{{border:1px solid #ddd;padding:.4rem;text-align:left}}img{{max-width:100%}}figure{{margin:2rem 0}}</style></head><body>
<h1>Beyond the Bars: {html.escape(str(config['battle_title']))}</h1><p class="warning"><strong>Data notice:</strong> {html.escape(warning)}</p>
<p>Automated detections are candidates, not proof. Rhyme and rebuttal results require manual review.</p>{images}{''.join(sections)}</body></html>""", encoding="utf-8")
    findings_path = directory / "research_findings.md"
    findings_path.write_text(_findings_markdown(config, tables, overlap, synthetic), encoding="utf-8")
    return {"json": json_path, "html": html_path, "markdown": findings_path}


def _findings_markdown(config: dict[str, Any], tables: dict[str, pd.DataFrame],
                       overlap: dict[str, Any], synthetic: bool) -> str:
    metrics = tables["vocabulary_metrics"].set_index("rapper")
    diversity = tables["lexical_diversity"].set_index("rapper")
    density = tables["rhyme_density"].set_index("rapper")
    rappers = [config["rapper_a"], config["rapper_b"]]
    computed = []
    for rapper in rappers:
        computed.append(
            f"- **{rapper}:** {int(metrics.loc[rapper, 'total_words'])} analyzed content words, "
            f"{int(metrics.loc[rapper, 'unique_words'])} unique; TTR "
            f"{diversity.loc[rapper, 'ttr_percent']:.2f}%; detected rhyme density "
            f"{density.loc[rapper, 'rhyme_density_percent']:.2f}%."
        )
    rebuttals = tables["potential_rebuttals"]
    rebuttal_note = "No candidates exceeded the configured threshold."
    if not rebuttals.empty:
        rebuttal_note = "\n".join(
            f"- {row.original_rapper} R{row.original_round_number}B{row.original_bar_number} → "
            f"{row.responding_rapper} R{row.responding_round_number}B{row.responding_bar_number}; "
            f"similarity {row.cosine_similarity:.4f}; manual judgment: **Not Reviewed**."
            for row in rebuttals.head(2).itertuples()
        )
    notice = "This run uses clearly labeled synthetic development data; do not report these as battle findings." if synthetic else "This draft reflects the supplied transcript; complete manual validation before making claims."
    return f"""# Research Findings — Working Template

> {notice}

## Automatically calculated observations

{chr(10).join(computed)}
- Shared content vocabulary: {overlap['shared_count']} words; Jaccard similarity: {overlap['jaccard_similarity']:.4f}.

These are computational observations, not researcher interpretations.

## Three linguistic-style discoveries (researcher completes)

For each item, provide: description; numerical result; round/bar reference; NLP technique; processing explanation; interpretation; reliability/limitations.

1. **[Finding 1 — pending real data and validation]**
2. **[Finding 2 — pending real data and validation]**
3. **[Finding 3 — pending real data and validation]**

## Rhyme evidence

- Pattern 1: **[Select and manually validate from `rhyme_schemes.csv`]**
- Pattern 2: **[Select and manually validate from `rhyme_schemes.csv`]**
- Pattern 3: **[Select and manually validate from `rhyme_schemes.csv`]**
- Correct potential internal rhyme: **[Select only after validation]**
- Incorrect or missed detection: **[Record in manual_validation.csv]**

Spelling/suffix similarity does not guarantee a phonetic rhyme; all heuristic matches require listening-based validation.

## Potential rebuttal candidates

{rebuttal_note}

Textual similarity does not prove a genuine rebuttal. Sarcasm, wordplay, indirect reference, delivery, and battle context can be missed by TF-IDF.

## Researcher interpretation

**[Explain whether each candidate is genuine, citing video context and timestamps.]**

## Limitation and improvement

- Limitation: rule-based rhyme keys cannot reliably represent all Filipino accents, code-switching, delivery, multisyllabic rhymes, or creative pronunciation.
- Proposed improvement: create a manually reviewed Filipino/Taglish pronunciation lexicon and evaluate tuned rules against annotated bars.
"""
