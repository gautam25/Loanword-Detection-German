#!/usr/bin/env python3
"""Reproduce the submitted Harmonic Mean table from the historical workbook."""

from argparse import ArgumentParser
from pathlib import Path

from loanword_detection.harmonic_mean import (
    extract_harmonic_mean_by_decade,
    extract_harmonic_mean_gold_summary,
    reproduce_reported_harmonic_mean,
)
from loanword_detection.paper_results import extract_reported_harmonic_mean


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument(
        "workbook",
        nargs="?",
        type=Path,
        default=ROOT / "data/source/harmonic_mean_calculations.xlsx",
    )
    parser.add_argument(
        "--paper-source",
        type=Path,
        default=ROOT / "paper/submitted/experiments.tex",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data/processed",
    )
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    by_decade = extract_harmonic_mean_by_decade(args.workbook)
    gold_summary = extract_harmonic_mean_gold_summary(args.workbook)
    reported = extract_reported_harmonic_mean(args.paper_source)
    reproduction = reproduce_reported_harmonic_mean(by_decade, reported)

    outputs = {
        "harmonic_mean_by_decade.csv": by_decade,
        "harmonic_mean_gold_summary.csv": gold_summary,
        "harmonic_mean_reproduction.csv": reproduction,
    }
    for filename, frame in outputs.items():
        frame.to_csv(args.output_dir / filename, index=False, encoding="utf-8-sig")

    print(f"Decade-level method rows: {len(by_decade)}")
    print(f"Gold Standard decade rows: {len(gold_summary)}")
    print(reproduction.to_string(index=False))


if __name__ == "__main__":
    main()
