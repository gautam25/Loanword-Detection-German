#!/usr/bin/env python3
"""Extract the 68-sentence benchmark and calculate corrected metrics."""

from argparse import ArgumentParser
from pathlib import Path

from loanword_detection.benchmark import extract_manual_scores, evaluate_manual_scores


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    scores = extract_manual_scores(args.workbook, include_arabic=False)
    metrics = evaluate_manual_scores(scores)
    scores.to_csv(args.output_dir / "benchmark_manual_scores.csv", index=False, encoding="utf-8-sig")
    metrics.to_csv(args.output_dir / "benchmark_metrics.csv", index=False, encoding="utf-8-sig")

    print(f"Evaluated sentences: {len(scores)}")
    print(
        "Human benchmark loanword occurrences (English/French/Latin): "
        f"{scores['gold_total_evaluated'].sum()}"
    )
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
