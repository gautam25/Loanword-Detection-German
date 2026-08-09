"""Source-preserving exports of parsed GPT predictions from the benchmark workbook."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

from loanword_detection.benchmark import (
    _annotation_text,
    _evaluated_human_rows,
    _integer,
    _split_annotation_items,
)


GPT_METHOD_COLUMNS = {
    "gpt_5_5_batch_50": {
        "method": "GPT-5.5 Classification with Large Batches",
        "input_sentence": 2,
        "model_word_count": None,
        "categories": {
            "Anglicism": {"count": 13, "words": 14},
            "Gallicism": {"count": 15, "words": 16},
            "Latinism": {"count": 17, "words": 18},
        },
        "uncertain_cases": None,
    },
    "gpt_5_4_mini_single": {
        "method": "GPT-5.4 mini Classification with Small Batches",
        "input_sentence": 44,
        "model_word_count": 45,
        "categories": {
            "Anglicism": {"count": 46, "words": 47},
            "Gallicism": {"count": 48, "words": 49},
            "Latinism": {"count": 50, "words": 51},
        },
        "uncertain_cases": 52,
    },
    "gpt_5_5_single": {
        "method": "GPT-5.5 Classification with Small Batches",
        "input_sentence": 62,
        "model_word_count": None,
        "categories": {
            "Anglicism": {"count": 63, "words": 64},
            "Gallicism": {"count": 65, "words": 66},
            "Latinism": {"count": 67, "words": 68},
        },
        "uncertain_cases": None,
    },
}


def _cell_address(column: int | None, row: int) -> str | None:
    if column is None:
        return None
    return f"{get_column_letter(column)}{row}"


def extract_gpt_prediction_lists(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
) -> pd.DataFrame:
    """Return one source-preserving prediction-list row per sentence and GPT method.

    These are the parsed prediction cells retained in the master workbook. They
    are not raw model responses and do not reconstruct missing request metadata.
    """

    workbook_path = Path(workbook_path)
    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook[sheet_name]
    rows: list[dict[str, object]] = []

    for source in _evaluated_human_rows(sheet):
        row_number = int(source["row_number"])
        for method_id, configuration in GPT_METHOD_COLUMNS.items():
            input_column = int(configuration["input_sentence"])
            word_count_column = configuration["model_word_count"]
            uncertain_column = configuration["uncertain_cases"]
            record: dict[str, object] = {
                "sentence_id": source["sentence_id"],
                "year": source["year"],
                "sample_position": source["sample_position"],
                "workbook_row": row_number,
                "human_benchmark_sentence": source["sentence"],
                "human_benchmark_word_count": source["word_count"],
                "method_id": method_id,
                "method": configuration["method"],
                "method_input_sentence": _annotation_text(
                    sheet.cell(row_number, input_column).value
                ),
                "model_reported_word_count": (
                    _integer(sheet.cell(row_number, int(word_count_column)).value)
                    if word_count_column is not None
                    else None
                ),
            }
            for category, columns in configuration["categories"].items():
                name = category.lower()
                count_column = int(columns["count"])
                words_column = int(columns["words"])
                raw_word_list = _annotation_text(
                    sheet.cell(row_number, words_column).value
                )
                listed_items = _split_annotation_items(raw_word_list)
                reported_count = _integer(
                    sheet.cell(row_number, count_column).value
                )
                record.update(
                    {
                        f"{name}_count": reported_count,
                        f"{name}s_raw": raw_word_list,
                        f"{name}_listed_item_count": len(listed_items),
                        f"{name}_count_list_difference": (
                            reported_count - len(listed_items)
                        ),
                        f"{name}_count_source_cell": _cell_address(
                            count_column, row_number
                        ),
                        f"{name}_words_source_cell": _cell_address(
                            words_column, row_number
                        ),
                    }
                )

            uncertain_raw = (
                _annotation_text(sheet.cell(row_number, int(uncertain_column)).value)
                if uncertain_column is not None
                else None
            )
            record.update(
                {
                    "uncertain_cases_raw": uncertain_raw,
                    "uncertain_item_count": len(
                        _split_annotation_items(uncertain_raw)
                    ),
                    "uncertain_cases_preservation_status": (
                        "preserved_in_workbook"
                        if uncertain_column is not None
                        else "not_preserved_in_workbook"
                    ),
                    "source_workbook": workbook_path.name,
                    "source_sheet": sheet_name,
                    "input_sentence_source_cell": _cell_address(
                        input_column, row_number
                    ),
                    "model_word_count_source_cell": _cell_address(
                        int(word_count_column)
                        if word_count_column is not None
                        else None,
                        row_number,
                    ),
                    "uncertain_cases_source_cell": _cell_address(
                        int(uncertain_column)
                        if uncertain_column is not None
                        else None,
                        row_number,
                    ),
                }
            )
            rows.append(record)

    result = pd.DataFrame(rows)
    expected_rows = 68 * len(GPT_METHOD_COLUMNS)
    if len(result) != expected_rows:
        raise ValueError(
            f"Expected {expected_rows} sentence-method rows, found {len(result)}."
        )
    return result


def extract_gpt_prediction_items(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
) -> pd.DataFrame:
    """Return one row per classified or uncertain GPT item retained in the workbook."""

    workbook_path = Path(workbook_path)
    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook[sheet_name]
    rows: list[dict[str, object]] = []

    for source in _evaluated_human_rows(sheet):
        row_number = int(source["row_number"])
        for method_id, configuration in GPT_METHOD_COLUMNS.items():
            input_column = int(configuration["input_sentence"])
            method_input_sentence = _annotation_text(
                sheet.cell(row_number, input_column).value
            )
            common = {
                "sentence_id": source["sentence_id"],
                "year": source["year"],
                "sample_position": source["sample_position"],
                "workbook_row": row_number,
                "human_benchmark_sentence": source["sentence"],
                "method_id": method_id,
                "method": configuration["method"],
                "method_input_sentence": method_input_sentence,
                "source_workbook": workbook_path.name,
                "source_sheet": sheet_name,
            }

            for category, columns in configuration["categories"].items():
                count_column = int(columns["count"])
                words_column = int(columns["words"])
                raw_word_list = _annotation_text(
                    sheet.cell(row_number, words_column).value
                )
                listed_items = _split_annotation_items(raw_word_list)
                reported_count = _integer(
                    sheet.cell(row_number, count_column).value
                )
                difference = reported_count - len(listed_items)
                status = (
                    "count_matches_list_length"
                    if difference == 0
                    else "count_list_disagreement"
                )
                for item_index, predicted_item in enumerate(listed_items, start=1):
                    rows.append(
                        {
                            **common,
                            "prediction_status": "classified",
                            "category": category,
                            "item_index": item_index,
                            "predicted_item": predicted_item,
                            "reported_category_count": reported_count,
                            "listed_item_count": len(listed_items),
                            "count_list_difference": difference,
                            "count_list_status": status,
                            "raw_word_list": raw_word_list,
                            "count_source_cell": _cell_address(
                                count_column, row_number
                            ),
                            "word_list_source_cell": _cell_address(
                                words_column, row_number
                            ),
                        }
                    )

            uncertain_column = configuration["uncertain_cases"]
            if uncertain_column is None:
                continue
            uncertain_column = int(uncertain_column)
            uncertain_raw = _annotation_text(
                sheet.cell(row_number, uncertain_column).value
            )
            uncertain_items = _split_annotation_items(uncertain_raw)
            for item_index, predicted_item in enumerate(uncertain_items, start=1):
                rows.append(
                    {
                        **common,
                        "prediction_status": "uncertain",
                        "category": None,
                        "item_index": item_index,
                        "predicted_item": predicted_item,
                        "reported_category_count": None,
                        "listed_item_count": len(uncertain_items),
                        "count_list_difference": None,
                        "count_list_status": "not_applicable",
                        "raw_word_list": uncertain_raw,
                        "count_source_cell": None,
                        "word_list_source_cell": _cell_address(
                            uncertain_column, row_number
                        ),
                    }
                )

    return pd.DataFrame(rows)
