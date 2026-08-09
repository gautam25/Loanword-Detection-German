from pathlib import Path

from loanword_detection.benchmark import extract_human_word_lists, extract_manual_scores
from loanword_detection.human_benchmark_corrections import (
    apply_authoritative_reconciliation,
    build_authoritative_totals,
    extract_authoritative_summary,
    load_authoritative_reconciliation,
)


ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "data/processed/dldh_master_analysis.xlsx"
RECONCILIATION = ROOT / "data/processed/human_benchmark_confirmed_corrections.csv"


def test_workbook_summary_is_authoritative_human_benchmark():
    sentence_rows = extract_human_word_lists(WORKBOOK)
    summary = extract_authoritative_summary(WORKBOOK)
    reconciliation = load_authoritative_reconciliation(RECONCILIATION)
    totals = build_authoritative_totals(sentence_rows, summary, reconciliation)

    correction = reconciliation.iloc[0]
    assert correction["sentence_id"] == "1880_01"
    assert correction["sentence_row_count"] == 4
    assert correction["authoritative_count"] == 5
    assert correction["summary_count_source_cell"] == "F94"
    assert "Bierpanschprozesse" in correction["authoritative_occurrences"]
    assert "Bierexport" in correction["authoritative_occurrences"]

    assert summary["latinism"].sum() == 78
    assert summary.loc[summary["year"] == 1880, "latinism"].item() == 6
    authoritative = totals.set_index("category")["authoritative_total"]
    assert authoritative.to_dict() == {
        "Anglicism": 8,
        "Gallicism": 62,
        "Latinism": 78,
        "Arabic": 1,
    }
    assert authoritative.drop("Arabic").sum() == 148
    assert authoritative.sum() == 149


def test_benchmark_scores_apply_authoritative_bier_occurrence():
    sentence_row_scores = extract_manual_scores(WORKBOOK, include_arabic=False)
    reconciliation = load_authoritative_reconciliation(RECONCILIATION)
    scores = apply_authoritative_reconciliation(
        sentence_row_scores,
        reconciliation,
        include_arabic=False,
    )

    assert sentence_row_scores["gold_total_evaluated"].sum() == 147
    assert scores["gold_total_evaluated"].sum() == 148
    sentence = scores.loc[scores["sentence_id"] == "1880_01"].iloc[0]
    assert sentence["sentence_row_gold_latinism"] == 4
    assert sentence["gold_latinism"] == 5
    assert sentence["gold_count_provenance"] == (
        "authoritative_workbook_summary_reconciled"
    )
    assert sentence["authoritative_reconciled_occurrences"].count("Bier [") == 2
