#!/usr/bin/env python3
"""Extract the submitted paper's reported Harmonic Mean table."""

from argparse import ArgumentParser
from pathlib import Path

from loanword_detection.paper_results import extract_reported_harmonic_mean


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument(
        "paper_source",
        type=Path,
        nargs="?",
        default=Path("paper/submitted/experiments.tex"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/reported_harmonic_mean.csv"),
    )
    args = parser.parse_args()
    results = extract_reported_harmonic_mean(args.paper_source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
