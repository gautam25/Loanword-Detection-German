#!/usr/bin/env python3
"""Extract the 68-sentence Human benchmark and its source annotations."""

from argparse import ArgumentParser
from pathlib import Path

from loanword_detection.benchmark import (
    evaluate_manual_scores,
    extract_human_annotation_items,
    extract_human_word_lists,
    extract_manual_scores,
    human_annotation_alignment_issues,
)
from loanword_detection.human_benchmark_corrections import (
    apply_authoritative_reconciliation,
    load_authoritative_reconciliation,
)


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    parser.add_argument(
        "--reconciliation",
        type=Path,
        default=ROOT / "data/processed/human_benchmark_confirmed_corrections.csv",
    )
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    sentence_row_scores = extract_manual_scores(args.workbook, include_arabic=False)
    reconciliation = load_authoritative_reconciliation(args.reconciliation)
    scores = apply_authoritative_reconciliation(
        sentence_row_scores,
        reconciliation,
        include_arabic=False,
    )
    metrics = evaluate_manual_scores(scores)
    word_lists = extract_human_word_lists(args.workbook)
    annotation_items = extract_human_annotation_items(args.workbook)
    alignment_issues = human_annotation_alignment_issues(args.workbook)

    outputs = {
        "benchmark_manual_scores.csv": scores,
        "benchmark_metrics.csv": metrics,
        "human_benchmark_word_lists.csv": word_lists,
        "human_benchmark_annotation_items.csv": annotation_items,
        "human_benchmark_alignment_issues.csv": alignment_issues,
    }
    for filename, frame in outputs.items():
        frame.to_csv(args.output_dir / filename, index=False, encoding="utf-8-sig")

    print(f"Evaluated sentences: {len(scores)}")
    print(
        "Human benchmark occurrences (Anglicism/Gallicism/Latinism): "
        f"{scores['gold_total_evaluated'].sum()}"
    )
    print(f"Transcribed Human benchmark word-list items: {len(annotation_items)}")
    print(
        "Count/word-list pairs requiring author adjudication: "
        f"{len(alignment_issues)}"
    )
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()
