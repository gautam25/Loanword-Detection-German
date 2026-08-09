#!/usr/bin/env python3
"""Regenerate the authoritative Human benchmark summary and reconciliation."""

from argparse import ArgumentParser
from pathlib import Path

from loanword_detection.benchmark import extract_human_word_lists
from loanword_detection.human_benchmark_corrections import (
    build_authoritative_totals,
    extract_authoritative_summary,
    load_authoritative_reconciliation,
)


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument(
        "--workbook",
        type=Path,
        default=ROOT / "data/processed/dldh_master_analysis.xlsx",
    )
    parser.add_argument(
        "--reconciliation",
        type=Path,
        default=ROOT / "data/processed/human_benchmark_confirmed_corrections.csv",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data/processed",
    )
    args = parser.parse_args()

    sentence_rows = extract_human_word_lists(args.workbook)
    summary = extract_authoritative_summary(args.workbook)
    reconciliation = load_authoritative_reconciliation(args.reconciliation)
    totals = build_authoritative_totals(sentence_rows, summary, reconciliation)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(
        args.output_dir / "human_benchmark_authoritative_by_decade.csv",
        index=False,
        encoding="utf-8-sig",
    )
    totals.to_csv(
        args.output_dir / "human_benchmark_confirmed_totals.csv",
        index=False,
        encoding="utf-8-sig",
    )

    authoritative = totals.set_index("category")["authoritative_total"]
    print(
        "Authoritative English/French/Latin occurrences: "
        f"{int(authoritative.drop('Arabic').sum())}"
    )
    print(
        "Authoritative occurrences including Arabic: "
        f"{int(authoritative.sum())}"
    )


if __name__ == "__main__":
    main()
