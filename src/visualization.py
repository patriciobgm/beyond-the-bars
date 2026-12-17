"""Consistent non-interactive charts for all required analyses."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import pandas as pd
import seaborn as sns


def _save(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()


def _bar_chart(frame: pd.DataFrame, x: str, y: str, title: str, ylabel: str,
               path: Path, colors: dict[str, str]) -> None:
    plt.figure(figsize=(8, 5))
    order = frame["rapper"].tolist()
    sns.barplot(data=frame, x=x, y=y, hue=x, palette=colors, legend=False, order=order)
    plt.title(title); plt.xlabel("Rapper"); plt.ylabel(ylabel)
    _save(path)


def generate_visualizations(
    metrics: pd.DataFrame, frequencies: pd.DataFrame, diversity: pd.DataFrame,
    rhymes: pd.DataFrame, density: pd.DataFrame, internal: pd.DataFrame,
    streaks: pd.DataFrame, overlap: dict[str, Any], ngrams: pd.DataFrame,
    heatmap: pd.DataFrame, output_dir: str | Path, colors: dict[str, str],
) -> list[Path]:
    """Generate the required PNG files and return their paths."""
    directory = Path(output_dir); directory.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    palette = {name: list(colors.values())[index % len(colors)]
               for index, name in enumerate(metrics["rapper"].tolist())}
    path = directory / "total_unique_words.png"
    melted = metrics.melt(id_vars="rapper", value_vars=["total_words", "unique_words"],
                           var_name="metric", value_name="words")
    plt.figure(figsize=(8, 5)); sns.barplot(
        data=melted, x="metric", y="words", hue="rapper", palette=palette
    )
    plt.title("Total and Unique Vocabulary Words"); plt.xlabel("Metric"); plt.ylabel("Words"); _save(path); paths.append(path)
    for rapper, group in frequencies.groupby("rapper", sort=False):
        path = directory / f"word_frequency_{_slug(rapper)}.png"
        plt.figure(figsize=(9, 6)); sns.barplot(data=group.sort_values("count"), x="count", y="word", color=palette[rapper])
        plt.title(f"Top Word Frequencies — {rapper}"); plt.xlabel("Occurrences"); plt.ylabel("Word"); _save(path); paths.append(path)
    path = directory / "comparative_word_frequency.png"
    pivot = frequencies.pivot_table(index="word", columns="rapper", values="count", fill_value=0).head(20)
    pivot.plot(kind="barh", figsize=(10, 7), color=[palette.get(c, "gray") for c in pivot.columns]); plt.title("Comparative Word Frequencies"); plt.xlabel("Occurrences"); plt.ylabel("Word"); _save(path); paths.append(path)
    for data, y, title, filename, ylabel in [
        (diversity, "ttr_percent", "Lexical Diversity (TTR)", "lexical_diversity.png", "TTR (%)"),
        (density, "rhyme_density_percent", "Detected Rhyme Density", "rhyme_density.png", "Bars in rhyme groups (%)"),
        (streaks, "longest_rhyme_streak", "Longest Consecutive Rhyme Streak", "rhyme_streak.png", "Consecutive bars"),
    ]:
        path = directory / filename; _bar_chart(data, "rapper", y, title, ylabel, path, palette); paths.append(path)
    path = directory / "rhyme_scheme.png"
    plt.figure(figsize=(11, max(4, len(rhymes) * .35))); group_names = list(dict.fromkeys(rhymes["rhyme_group"]))
    group_colors = dict(zip(group_names, sns.color_palette("husl", len(group_names))))
    for position, row in rhymes.reset_index(drop=True).iterrows():
        plt.scatter(position, 0, s=600, color=group_colors[row["rhyme_group"]]); plt.text(position, 0, row["rhyme_group"], ha="center", va="center", fontsize=8)
    plt.xticks(range(len(rhymes)), [f"{r.rapper}\nR{r.round_number}B{r.bar_number}" for r in rhymes.itertuples()], rotation=60, ha="right"); plt.yticks([]); plt.title("Color-Coded End-Rhyme Scheme (U = unmatched)"); _save(path); paths.append(path)
    path = directory / "internal_rhyme_distribution.png"
    counts = internal.groupby("rapper").size().reindex(metrics["rapper"], fill_value=0).reset_index(name="matches")
    _bar_chart(counts, "rapper", "matches", "Potential Internal Rhyme Distribution", "Detected pairs", path, palette); paths.append(path)
    path = directory / "vocabulary_overlap.png"; plt.figure(figsize=(8, 5)); ax = plt.gca(); ax.add_patch(Circle((.42,.5),.28,color=list(palette.values())[0],alpha=.45)); ax.add_patch(Circle((.58,.5),.28,color=list(palette.values())[1],alpha=.45));
    plt.text(.28,.5,len(overlap["rapper_a_exclusive"]),ha="center",va="center",fontsize=16); plt.text(.5,.5,overlap["shared_count"],ha="center",va="center",fontsize=16); plt.text(.72,.5,len(overlap["rapper_b_exclusive"]),ha="center",va="center",fontsize=16); plt.text(.25,.15,overlap["rapper_a"],ha="center"); plt.text(.75,.15,overlap["rapper_b"],ha="center"); plt.xlim(0,1); plt.ylim(0,1); plt.axis("off"); plt.title(f"Vocabulary Overlap (Jaccard = {overlap['jaccard_similarity']:.3f})"); _save(path); paths.append(path)
    for size, name in ((2, "bigram"), (3, "trigram")):
        path = directory / f"{name}_frequency.png"; subset = ngrams[ngrams["n"] == size].copy()
        plt.figure(figsize=(10, 7)); sns.barplot(data=subset.head(20), x="count", y="phrase", hue="rapper", palette=palette); plt.title(f"Top {name.title()} Frequencies"); plt.xlabel("Occurrences"); plt.ylabel(name.title()); _save(path); paths.append(path)
    path = directory / "tfidf_similarity_heatmap.png"; plt.figure(figsize=(max(8,len(heatmap)*.6),max(6,len(heatmap)*.5)))
    if heatmap.empty: plt.text(.5,.5,"No TF-IDF vocabulary",ha="center")
    else: sns.heatmap(heatmap, cmap="mako", vmin=0, vmax=1, annot=len(heatmap)<=15, fmt=".2f")
    plt.title("TF-IDF Cosine Similarity Between Bars"); plt.xlabel("Bar"); plt.ylabel("Bar"); _save(path); paths.append(path)
    return paths


def _slug(value: str) -> str:
    return "".join(char.lower() if char.isalnum() else "_" for char in str(value)).strip("_")
