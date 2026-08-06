from pathlib import Path

import pandas as pd

from loanword_detection.source_workbooks import (
    build_figure4_table,
    lemma_workbook_summary,
    load_corrected_sentences,
    validate_corrected_sentence_export,
)

ROOT = Path(__file__).resolve().parents[1]


def test_author_source_workbook_invariants():
    summary = lemma_workbook_summary(ROOT / "data/source/lemma_frequency_data.xlsx")
    assert summary == {
        "decade_specific_rows": 50_489,
        "unique_lemma_pos_units": 20_089,
        "nonblank_unique_lemma_pos_units": 20_088,
        "unusable_or_misaligned_rows": 208,
        "inconsistent_lemma_pos_classes": 343,
    }
    sentences = load_corrected_sentences(
        ROOT / "data/source/spelling_corrected_modernized_sentences.xlsx"
    )
    assert len(sentences) == 12_444
    assert sentences.groupby("decade").size().loc[1940] == 444


def test_corrected_sentence_export_matches_master_workbook():
    problems = validate_corrected_sentence_export(
        ROOT / "data/source/spelling_corrected_modernized_sentences.xlsx",
        ROOT / "data/processed/dldh_master_analysis.xlsx",
    )
    assert problems == []


def test_figure4_is_complete():
    figure = build_figure4_table(
        ROOT / "data/source/lemma_frequency_data.xlsx",
        ROOT / "data/processed/normalized_trends.csv",
    )
    assert len(figure) == 102
    assert set(figure["method"]) == {"gpt_5_5_batch_50", "lemma_frequency"}
    assert set(figure["category"]) == {"anglicism", "gallicism", "latinism"}
    assert pd.notna(figure["relative_change_vs_1860"]).all()
