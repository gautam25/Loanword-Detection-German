from pathlib import Path

from loanword_detection.gpt_predictions import (
    extract_gpt_prediction_items,
    extract_gpt_prediction_lists,
)

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "data/processed/dldh_master_analysis.xlsx"


def test_gpt_prediction_lists_preserve_all_sentence_method_rows():
    predictions = extract_gpt_prediction_lists(WORKBOOK)

    assert len(predictions) == 204
    assert predictions.groupby("method_id").size().to_dict() == {
        "gpt_5_4_mini_single": 68,
        "gpt_5_5_batch_50": 68,
        "gpt_5_5_single": 68,
    }
    assert set(predictions["method"]) == {
        "GPT-5.5 Classification with Large Batches",
        "GPT-5.5 Classification with Small Batches",
        "GPT-5.4 mini Classification with Small Batches",
    }

    for category in ("anglicism", "gallicism", "latinism"):
        assert (predictions[f"{category}_count_list_difference"] == 0).all()
        positive = predictions[predictions[f"{category}_count"] > 0]
        assert positive[f"{category}s_raw"].notna().all()

    first_large = predictions[
        predictions["method_id"] == "gpt_5_5_batch_50"
    ].iloc[0]
    assert first_large["gallicisms_raw"] == "Reform"
    assert first_large["latinisms_raw"] == "correct"


def test_gpt_prediction_items_are_complete_and_keep_uncertain_cases_separate():
    predictions = extract_gpt_prediction_lists(WORKBOOK)
    items = extract_gpt_prediction_items(WORKBOOK)
    classified = items[items["prediction_status"] == "classified"]
    uncertain = items[items["prediction_status"] == "uncertain"]

    assert len(items) == 318
    assert len(classified) == 304
    assert len(uncertain) == 14
    assert classified.groupby("method_id").size().to_dict() == {
        "gpt_5_4_mini_single": 68,
        "gpt_5_5_batch_50": 96,
        "gpt_5_5_single": 140,
    }
    assert set(classified["count_list_status"]) == {
        "count_matches_list_length"
    }
    assert uncertain["category"].isna().all()
    assert set(uncertain["method_id"]) == {"gpt_5_4_mini_single"}
    assert predictions["uncertain_item_count"].sum() == 14


def test_only_preserved_gpt_fields_are_exported():
    predictions = extract_gpt_prediction_lists(WORKBOOK)
    large = predictions[predictions["method_id"] == "gpt_5_5_batch_50"]
    mini = predictions[predictions["method_id"] == "gpt_5_4_mini_single"]
    small = predictions[predictions["method_id"] == "gpt_5_5_single"]

    assert large["model_reported_word_count"].isna().all()
    assert small["model_reported_word_count"].isna().all()
    assert mini["model_reported_word_count"].notna().all()
    assert set(mini["uncertain_cases_preservation_status"]) == {
        "preserved_in_workbook"
    }
    assert set(large["uncertain_cases_preservation_status"]) == {
        "not_preserved_in_workbook"
    }
    assert set(small["uncertain_cases_preservation_status"]) == {
        "not_preserved_in_workbook"
    }
