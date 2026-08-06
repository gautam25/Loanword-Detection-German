import pandas as pd

from loanword_detection.sampling import DEFAULT_URL_TEMPLATE, SYNTAXCHANGE_COMMIT, balanced_sample


def test_shortage_policy_retains_available_items():
    frame = pd.DataFrame(
        {
            "year": [1940] * 6,
            "sentence": ["x"] * 6,
            "word_count": [5, 6, 20, 21, 50, 51],
            "group": ["short", "short", "medium", "medium", "long", "long"],
        }
    )
    sample, summary = balanced_sample(frame, per_group=3, shortage_policy="all_available")
    assert len(sample) == 6
    assert set(summary["selected_sentences"]) == {2}


def test_corpus_url_is_commit_pinned():
    assert SYNTAXCHANGE_COMMIT in DEFAULT_URL_TEMPLATE
    assert "/main/" not in DEFAULT_URL_TEMPLATE
