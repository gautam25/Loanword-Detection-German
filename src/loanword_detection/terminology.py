"""Canonical terminology from the submitted paper."""

METHOD_LABELS = {
    "gpt_5_5_batch_50": "GPT-5.5 Classification with Large Batches",
    "gpt_5_5_single": "GPT-5.5 Classification with Small Batches",
    "gpt_5_4_mini_single": "GPT-5.4 mini Classification with Small Batches",
    "lemma_frequency": "Lemma-frequency language-model pipeline",
    "dictionary_exact": "Kaikki dictionary pipeline",
}

EVALUATION_LABELS = {
    "correct_category": "exact match",
    "wrong_category": "category error",
    "missed": "missing",
    "extra_prediction": "false positive",
    "precision": "Exact Match Precision",
    "recall": "Exact Match Recall",
    "f1": "Harmonic Mean",
}
