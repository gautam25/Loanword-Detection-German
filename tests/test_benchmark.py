import pandas as pd

from loanword_detection.benchmark import evaluate_manual_scores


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
