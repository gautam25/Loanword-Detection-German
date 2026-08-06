from pathlib import Path

from loanword_detection.paper_results import extract_reported_harmonic_mean

ROOT = Path(__file__).resolve().parents[1]


def test_extract_reported_harmonic_mean():
    results = extract_reported_harmonic_mean(ROOT / "paper/submitted/experiments.tex")
    assert results["method_id"].tolist() == [
        "gpt_5_5_single",
        "lemma_frequency",
        "gpt_5_5_batch_50",
        "gpt_5_4_mini_single",
        "dictionary_exact",
    ]
    assert results["harmonic_mean_percent"].tolist() == [79.47, 71.31, 69.0, 18.1, 17.0]
