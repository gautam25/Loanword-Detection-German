from pathlib import Path

import pandas as pd

from loanword_detection.benchmark import (
    evaluate_manual_scores,
    extract_human_annotation_items,
    extract_human_word_lists,
    extract_manual_scores,
    human_annotation_alignment_issues,
)

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "data/processed/dldh_master_analysis.xlsx"


def test_metrics_use_fixed_denominator():
    scores = pd.DataFrame(
        {
            "example_correct": [3],
            "example_wrong_category": [1],
            "example_extra": [2],
            "example_recalculated_missed": [6],
            "example_reported_missed": [5],
        }
    )
    metrics = evaluate_manual_scores(scores, methods=["example"])
    detection = metrics[metrics["task"] == "detection"].iloc[0]
    strict = metrics[metrics["task"] == "strict_category"].iloc[0]

    assert detection["tp"] == 4
    assert detection["fp"] == 2
    assert detection["fn"] == 6
    assert strict["tp"] == 3
    assert strict["fp"] == 3
    assert strict["fn"] == 7


def test_human_benchmark_word_lists_are_preserved():
    word_lists = extract_human_word_lists(WORKBOOK)
    manual_scores = extract_manual_scores(WORKBOOK)

    assert len(word_lists) == 68
    assert word_lists["word_count"].sum() == 2_050
    assert word_lists["human_anglicism_count"].sum() == 8
    assert word_lists["human_gallicism_count"].sum() == 62
    assert word_lists["human_latinism_count"].sum() == 77
    assert word_lists["human_arabic_count"].sum() == 1
    assert word_lists.iloc[0]["human_gallicism_words_raw"] == "Reform"
    assert word_lists.iloc[0]["human_latinism_words_raw"] == "correct"
    assert manual_scores.iloc[0]["human_gallicisms_raw"] == "Reform"
    assert manual_scores.iloc[0]["human_latinisms_raw"] == "correct"

    for category in ("anglicism", "gallicism", "latinism", "arabic"):
        positive = word_lists[word_lists[f"human_{category}_count"] > 0]
        assert positive[f"human_{category}_words_raw"].notna().all()


def test_human_annotation_items_and_alignment_issues_are_explicit():
    items = extract_human_annotation_items(WORKBOOK)
    issues = human_annotation_alignment_issues(WORKBOOK)

    assert len(items) == 132
    assert items.groupby("category").size().to_dict() == {
        "Anglicism": 6,
        "Arabic": 1,
        "Gallicism": 54,
        "Latinism": 71,
    }
    assert len(issues) == 15
    assert issues.groupby("category").size().to_dict() == {
        "Anglicism": 2,
        "Gallicism": 5,
        "Latinism": 8,
    }
    assert set(issues["adjudication_status"]) == {"needs_author_adjudication"}
    assert issues["raw_word_list"].notna().all()
