#!/usr/bin/env python3
"""Validate repository structure and reported numerical invariants."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import sys

import pandas as pd
from pandas.testing import assert_frame_equal

from loanword_detection.benchmark import (
    evaluate_manual_scores,
    extract_human_annotation_items,
    extract_human_word_lists,
    extract_manual_scores,
    human_annotation_alignment_issues,
)
from loanword_detection.harmonic_mean import (
    extract_harmonic_mean_by_decade,
    extract_harmonic_mean_gold_summary,
    reproduce_reported_harmonic_mean,
    validate_harmonic_mean_workbook,
)
from loanword_detection.human_benchmark_corrections import (
    apply_authoritative_reconciliation,
    build_authoritative_totals,
    extract_authoritative_summary,
    load_authoritative_reconciliation,
)
from loanword_detection.paper_results import extract_reported_harmonic_mean
from loanword_detection.report_validation import validate_report_workbook
from loanword_detection.source_workbooks import (
    build_figure4_table,
    extract_lemma_trends,
    lemma_quality_issues,
    lemma_workbook_summary,
    load_corrected_sentences,
    validate_corrected_sentence_export,
)
from loanword_detection.trends import extract_normalized_trends

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "data/processed/dldh_master_analysis.xlsx"
LEMMA_WORKBOOK = ROOT / "data/source/lemma_frequency_data.xlsx"
CORRECTED_WORKBOOK = ROOT / "data/source/spelling_corrected_modernized_sentences.xlsx"
HARMONIC_MEAN_WORKBOOK = ROOT / "data/source/harmonic_mean_calculations.xlsx"
HUMAN_CORRECTIONS = ROOT / "data/processed/human_benchmark_confirmed_corrections.csv"
HUMAN_CONFIRMED_TOTALS = ROOT / "data/processed/human_benchmark_confirmed_totals.csv"
HUMAN_AUTHORITATIVE_BY_DECADE = (
    ROOT / "data/processed/human_benchmark_authoritative_by_decade.csv"
)
NORMALIZED = ROOT / "data/processed/normalized_trends.csv"
REQUIRED = [
    ".github/workflows/tests.yml",
    ".gitattributes",
    ".gitignore",
    "README.md",
    "pyproject.toml",
    "requirements.txt",
    "requirements-lock.txt",
    "data/source_manifest.json",
    "data/source/lemma_frequency_data.xlsx",
    "data/source/spelling_corrected_modernized_sentences.xlsx",
    "data/source/harmonic_mean_calculations.xlsx",
    "data/processed/dldh_master_analysis.xlsx",
    "data/processed/benchmark_manual_scores.csv",
    "data/processed/benchmark_metrics.csv",
    "data/processed/human_benchmark_word_lists.csv",
    "data/processed/human_benchmark_annotation_items.csv",
    "data/processed/human_benchmark_alignment_issues.csv",
    "data/processed/human_benchmark_confirmed_corrections.csv",
    "data/processed/human_benchmark_confirmed_totals.csv",
    "data/processed/human_benchmark_authoritative_by_decade.csv",
    "data/processed/normalized_trends.csv",
    "data/processed/lemma_frequency_trends.csv",
    "data/processed/lemma_classification_issues.csv",
    "data/processed/figure4_relative_change.csv",
    "data/processed/reported_harmonic_mean.csv",
    "data/processed/harmonic_mean_by_decade.csv",
    "data/processed/harmonic_mean_gold_summary.csv",
    "data/processed/harmonic_mean_reproduction.csv",
    "docs/reproducibility.md",
    "docs/human_benchmark.md",
    "docs/terminology.md",
    "prompts/sentence_level_three_categories.txt",
    "prompts/sentence_level_four_categories.txt",
    "prompts/README.md",
    "prompts/gpt_5_5_large_batches.txt",
    "prompts/gpt_5_5_large_batches_readable.md",
    "prompts/lemma_classification.txt",
    "notebooks/01_extract_sentences.ipynb",
    "notebooks/02_extract_lemmas.ipynb",
    "notebooks/03_dictionary_lookup.ipynb",
    "notebooks/04_llm_classification.ipynb",
    "notebooks/05_evaluate_benchmark.ipynb",
    "notebooks/06_create_figures.ipynb",
    "paper/submitted/main.tex",
    "paper/submitted/Methods.tex",
    "paper/submitted/experiments.tex",
    "paper/submitted/appendix.tex",
    "paper/submitted/SOURCE_ARCHIVE_SHA256.txt",
    "paper/CORRECTION.md",
    "paper/revised/README.md",
    "paper/revised/report_corrected_148.pdf",
]


def _compare_csv(expected_path: Path, actual: pd.DataFrame, label: str) -> str | None:
    expected = pd.read_csv(expected_path)
    expected = expected.where(pd.notna(expected), float("nan"))
    actual = actual.where(pd.notna(actual), float("nan"))
    try:
        assert_frame_equal(
            expected.reset_index(drop=True),
            actual.reset_index(drop=True),
            check_dtype=False,
            check_exact=False,
            rtol=1e-9,
            atol=1e-8,
        )
    except AssertionError as exc:
        return f"{label} does not match regeneration: {str(exc).splitlines()[0]}"
    return None


def _file_digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = ArgumentParser()
    parser.add_argument(
        "--strict-provenance",
        action="store_true",
        help="Fail for unresolved historical provenance and source-quality warnings.",
    )
    args = parser.parse_args()
    problems: list[str] = []
    warnings: list[str] = []

    for relative in REQUIRED:
        if not (ROOT / relative).exists():
            problems.append(f"Missing: {relative}")

    if WORKBOOK.exists():
        problems.extend(validate_report_workbook(WORKBOOK))
        sentence_row_scores = extract_manual_scores(WORKBOOK, include_arabic=False)
        reconciliation = load_authoritative_reconciliation(HUMAN_CORRECTIONS)
        scores = apply_authoritative_reconciliation(
            sentence_row_scores,
            reconciliation,
            include_arabic=False,
        )
        metrics = evaluate_manual_scores(scores)
        human_word_lists = extract_human_word_lists(WORKBOOK)
        authoritative_summary = extract_authoritative_summary(WORKBOOK)
        authoritative_totals = build_authoritative_totals(
            human_word_lists,
            authoritative_summary,
            reconciliation,
        )
        human_annotation_items = extract_human_annotation_items(WORKBOOK)
        human_alignment_issues = human_annotation_alignment_issues(WORKBOOK)
        trends = extract_normalized_trends(WORKBOOK)
        for path, frame, label in (
            (ROOT / "data/processed/benchmark_manual_scores.csv", scores, "benchmark scores"),
            (ROOT / "data/processed/benchmark_metrics.csv", metrics, "benchmark metrics"),
            (
                ROOT / "data/processed/human_benchmark_word_lists.csv",
                human_word_lists,
                "Human benchmark word lists",
            ),
            (
                ROOT / "data/processed/human_benchmark_annotation_items.csv",
                human_annotation_items,
                "Human benchmark annotation items",
            ),
            (
                ROOT / "data/processed/human_benchmark_alignment_issues.csv",
                human_alignment_issues,
                "Human benchmark alignment issues",
            ),
            (
                HUMAN_AUTHORITATIVE_BY_DECADE,
                authoritative_summary,
                "authoritative Human benchmark decade summary",
            ),
            (
                HUMAN_CONFIRMED_TOTALS,
                authoritative_totals,
                "authoritative Human benchmark totals",
            ),
            (NORMALIZED, trends, "workbook trend table"),
        ):
            if path.exists() and (mismatch := _compare_csv(path, frame, label)):
                problems.append(mismatch)
        if len(human_alignment_issues) != 15:
            problems.append(
                "Expected 15 Human benchmark count/word-list disagreements, "
                f"found {len(human_alignment_issues)}"
            )
        warnings.append(
            "The Human benchmark word lists are preserved and exported, but 15 "
            "other sentence-category count/word-list pairs require author adjudication; "
            "see human_benchmark_alignment_issues.csv."
        )
        authoritative = authoritative_totals.set_index("category")[
            "authoritative_total"
        ]
        if int(authoritative.drop("Arabic").sum()) != 148:
            problems.append(
                "Authoritative Human benchmark does not contain 148 "
                "Anglicism/Gallicism/Latinism occurrences."
            )
        if int(authoritative.sum()) != 149:
            problems.append(
                "Authoritative Human benchmark does not contain 149 occurrences "
                "including Arabic."
            )

    paper_results_source = ROOT / "paper/submitted/experiments.tex"
    paper_results_csv = ROOT / "data/processed/reported_harmonic_mean.csv"
    if paper_results_source.exists() and paper_results_csv.exists():
        reported = extract_reported_harmonic_mean(paper_results_source)
        if mismatch := _compare_csv(
            paper_results_csv,
            reported,
            "reported Harmonic Mean table",
        ):
            problems.append(mismatch)

        if HARMONIC_MEAN_WORKBOOK.exists():
            problems.extend(validate_harmonic_mean_workbook(HARMONIC_MEAN_WORKBOOK))
            harmonic_by_decade = extract_harmonic_mean_by_decade(
                HARMONIC_MEAN_WORKBOOK
            )
            harmonic_gold = extract_harmonic_mean_gold_summary(
                HARMONIC_MEAN_WORKBOOK
            )
            harmonic_reproduction = reproduce_reported_harmonic_mean(
                harmonic_by_decade,
                reported,
            )
            for path, frame, label in (
                (
                    ROOT / "data/processed/harmonic_mean_by_decade.csv",
                    harmonic_by_decade,
                    "Harmonic Mean decade calculations",
                ),
                (
                    ROOT / "data/processed/harmonic_mean_gold_summary.csv",
                    harmonic_gold,
                    "historical Gold Standard summary",
                ),
                (
                    ROOT / "data/processed/harmonic_mean_reproduction.csv",
                    harmonic_reproduction,
                    "Harmonic Mean reproduction",
                ),
            ):
                if path.exists() and (mismatch := _compare_csv(path, frame, label)):
                    problems.append(mismatch)
            if not harmonic_reproduction["reproduces_paper_value"].all():
                problems.append(
                    "Historical calculation workbook does not reproduce every "
                    "reported Harmonic Mean value."
                )

    if LEMMA_WORKBOOK.exists() and NORMALIZED.exists():
        frames = [
            extract_lemma_trends(LEMMA_WORKBOOK, NORMALIZED, alignment_policy=policy)
            for policy in ("as_stored", "aligned_only")
        ]
        regenerated_trends = pd.concat(frames, ignore_index=True)
        checks = (
            (
                ROOT / "data/processed/lemma_frequency_trends.csv",
                regenerated_trends,
                "lemma trends",
            ),
            (
                ROOT / "data/processed/lemma_classification_issues.csv",
                lemma_quality_issues(LEMMA_WORKBOOK),
                "lemma quality issues",
            ),
            (
                ROOT / "data/processed/figure4_relative_change.csv",
                build_figure4_table(LEMMA_WORKBOOK, NORMALIZED),
                "relative-change comparison",
            ),
        )
        for path, frame, label in checks:
            if path.exists() and (mismatch := _compare_csv(path, frame, label)):
                problems.append(mismatch)
        summary = lemma_workbook_summary(LEMMA_WORKBOOK)
        if summary["unique_lemma_pos_units"] != 20_089:
            problems.append("Lemma workbook does not contain 20,089 distinct lemma–POS units")
        warnings.append(
            "The paper's reported 20,089 distinct lemma–POS units include one "
            "blank-NOUN unit (20,088 nonblank units). The source workbook also contains "
            f"{summary['unusable_or_misaligned_rows']} blank/misaligned rows and "
            f"{summary['inconsistent_lemma_pos_classes']} lemma–POS units with inconsistent "
            "classes across decades; see lemma_classification_issues.csv."
        )

    if CORRECTED_WORKBOOK.exists():
        if len(load_corrected_sentences(CORRECTED_WORKBOOK)) != 12_444:
            problems.append("Corrected-sentence workbook does not contain 12,444 rows")
        problems.extend(validate_corrected_sentence_export(CORRECTED_WORKBOOK, WORKBOOK))

    for path in (ROOT / "notebooks").glob("*.ipynb"):
        notebook = json.loads(path.read_text(encoding="utf-8"))
        if notebook.get("nbformat") != 4:
            problems.append(f"Unexpected notebook format: {path.name}")
        if any(
            cell.get("outputs")
            for cell in notebook.get("cells", [])
            if cell.get("cell_type") == "code"
        ):
            problems.append(f"Saved outputs found: {path.name}")
        if not any(cell.get("cell_type") == "markdown" for cell in notebook.get("cells", [])):
            problems.append(f"No Markdown documentation: {path.name}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if "USERNAME/REPOSITORY" in readme:
        problems.append("README still contains the placeholder repository URL")
    canonical_method_names = (
        "GPT-5.5 Classification with Large Batches",
        "GPT-5.5 Classification with Small Batches",
        "GPT-5.4 mini Classification with Small Batches",
        "Lemma-frequency language-model pipeline",
        "Kaikki dictionary pipeline",
    )
    for method_name in canonical_method_names:
        if method_name not in readme:
            problems.append(f"README is missing the paper terminology: {method_name}")
    for noncanonical in ("GPT-5.4-mini", "GPT5.5", "GPT5.4-mini"):
        if noncanonical in readme:
            problems.append(f"README uses a non-paper model-name form: {noncanonical}")

    manifest_path = ROOT / "data/source_manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for relative, metadata in manifest.get("committed_artifacts", {}).items():
            path = ROOT / relative
            if path.exists() and metadata.get("sha256") != _file_digest(path):
                problems.append(f"Checksum mismatch: {relative}")
        for label, resource in manifest.get("historical_gaps", {}).items():
            if resource.get("status") != "resolved":
                warnings.append(f"{label}: {resource.get('note', 'metadata missing')}")

    if warnings:
        print("Provenance and data-quality warnings:")
        for warning in warnings:
            print(f"- {warning}")
        if args.strict_provenance:
            problems.extend(warnings)
    if problems:
        print("Repository validation failed:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("Repository validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
