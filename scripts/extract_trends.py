#!/usr/bin/env python3
"""Export trend tables stored for two methods in the master workbook."""

from argparse import ArgumentParser
from pathlib import Path

from loanword_detection.trends import extract_normalized_trends


def main() -> None:
    parser = ArgumentParser(
        description=(
            "Export normalized rates for GPT-5.5 Classification with Large "
            "Batches and the Kaikki dictionary pipeline stored in the master "
            "workbook. The relative-change comparison is built separately by "
            "scripts/build_source_outputs.py."
        )
    )
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output", type=Path, default=Path("results/normalized_trends.csv"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    trends = extract_normalized_trends(args.workbook)
    trends.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Saved {len(trends)} rows to {args.output}")


if __name__ == "__main__":
    main()
