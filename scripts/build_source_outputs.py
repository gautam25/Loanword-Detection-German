#!/usr/bin/env python3
"""Regenerate source-workbook trend tables used by the report."""

from argparse import ArgumentParser
from pathlib import Path

from loanword_detection.source_workbooks import (
    build_figure4_table,
    extract_lemma_trends,
    lemma_quality_issues,
    lemma_workbook_summary,
)


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument(
        "--lemma-workbook",
        type=Path,
        default=Path("data/source/lemma_frequency_data.xlsx"),
    )
    parser.add_argument(
        "--normalized-trends",
        type=Path,
        default=Path("data/processed/normalized_trends.csv"),
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    all_trends = []
    for policy in ("as_stored", "aligned_only"):
        all_trends.append(
            extract_lemma_trends(
                args.lemma_workbook,
                args.normalized_trends,
                alignment_policy=policy,
            )
        )
    import pandas as pd

    trends = pd.concat(all_trends, ignore_index=True)
    trends.to_csv(
        args.output_dir / "lemma_frequency_trends.csv",
        index=False,
        encoding="utf-8-sig",
    )
    issues = lemma_quality_issues(args.lemma_workbook)
    issues.to_csv(
        args.output_dir / "lemma_classification_issues.csv",
        index=False,
        encoding="utf-8-sig",
    )
    figure4 = build_figure4_table(args.lemma_workbook, args.normalized_trends)
    figure4.to_csv(
        args.output_dir / "figure4_relative_change.csv",
        index=False,
        encoding="utf-8-sig",
    )
    print(lemma_workbook_summary(args.lemma_workbook))
    print(
        f"Saved {len(trends)} lemma trend rows, {len(issues)} flagged rows, "
        f"and {len(figure4)} relative-change comparison rows."
    )


if __name__ == "__main__":
    main()
