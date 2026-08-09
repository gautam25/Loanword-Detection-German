from pathlib import Path

from loanword_detection.harmonic_mean import (
    extract_harmonic_mean_by_decade,
    extract_harmonic_mean_gold_summary,
    reproduce_reported_harmonic_mean,
    validate_harmonic_mean_workbook,
)
from loanword_detection.paper_results import extract_reported_harmonic_mean


ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "data/source/harmonic_mean_calculations.xlsx"


def test_historical_harmonic_mean_workbook_invariants():
    assert validate_harmonic_mean_workbook(WORKBOOK) == []

    gold = extract_harmonic_mean_gold_summary(WORKBOOK)
    assert len(gold) == 17
    assert gold["full_tokens"].sum() == 2_050
    assert gold[["anglicism", "gallicism", "latinism", "arabic_origin"]].sum().to_dict() == {
        "anglicism": 8,
        "gallicism": 62,
        "latinism": 78,
        "arabic_origin": 1,
    }
    row_1880 = gold.loc[gold["year"] == 1880].iloc[0]
    assert row_1880["latinism"] == 6
    assert row_1880["gold_standard"] == 10


def test_all_reported_harmonic_mean_values_are_reproduced():
    by_decade = extract_harmonic_mean_by_decade(WORKBOOK)
    reported = extract_reported_harmonic_mean(ROOT / "paper/submitted/experiments.tex")
    reproduction = reproduce_reported_harmonic_mean(by_decade, reported)

    assert len(by_decade) == 85
    assert by_decade.groupby("method_id").size().eq(17).all()
    assert reproduction["reproduces_paper_value"].all()
    assert reproduction.set_index("method_id")["rounded_computed_percent"].to_dict() == {
        "gpt_5_5_single": 79.47,
        "lemma_frequency": 71.31,
        "gpt_5_5_batch_50": 69.0,
        "gpt_5_4_mini_single": 18.1,
        "dictionary_exact": 17.0,
    }
