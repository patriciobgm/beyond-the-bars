"""Command-line entry point for Beyond the Bars."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.data_loader import DataValidationError
from src.pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Explainable FlipTop transcript NLP analysis")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", type=Path, help="Researcher-prepared transcript CSV")
    group.add_argument("--demo", action="store_true", help="Run clearly labeled synthetic data")
    parser.add_argument("--config", type=Path, help="Settings JSON (default: config/settings.json)")
    return parser


def main() -> int:
    root = Path(__file__).resolve().parent
    args = build_parser().parse_args()
    input_path = root / "data/sample/synthetic_transcript.csv" if args.demo else args.input
    config_path = args.config or root / "config/settings.json"
    if args.demo:
        print("*** DEMONSTRATION MODE: SYNTHETIC TEST DATA, NOT AN ACTUAL FLIPTOP TRANSCRIPT ***")
    try:
        result = run_pipeline(input_path, config_path, root, synthetic=args.demo)
    except (FileNotFoundError, DataValidationError, ValueError, KeyError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    print("\nSummary")
    print(result["tables"]["vocabulary_metrics"].to_string(index=False))
    print("\nLexical diversity")
    print(result["tables"]["lexical_diversity"].to_string(index=False))
    count = len(result["tables"]["potential_rebuttals"])
    print(f"\nPotential rebuttal candidates above threshold: {count}")
    print(f"Outputs: {root / 'outputs'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
