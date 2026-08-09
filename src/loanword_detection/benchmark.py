"""Extraction and evaluation helpers for the manually scored benchmark workbook."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Iterable

import pandas as pd
from openpyxl.utils import get_column_letter
from openpyxl import load_workbook

METHOD_COLUMNS = {
    "gpt_5_5_batch_50": {
        "correct": 22,
        "reported_missed": 23,
        "extra": 24,
        "wrong_category": 25,
    },
    "dictionary_exact": {
        "correct": 39,
        "reported_missed": 40,
        "extra": 41,
        "wrong_category": 42,
    },
    "gpt_5_4_mini_single": {
        "correct": 55,
        "reported_missed": 56,
        "extra": 57,
        "wrong_category": 58,
    },
    "gpt_5_5_single": {
        "correct": 71,
        "reported_missed": 72,
        "extra": 73,
        "wrong_category": 74,
    },
}

HUMAN_CATEGORY_COLUMNS = {
    "Anglicism": {"count": 4, "words": 5},
    "Gallicism": {"count": 6, "words": 7},
    "Latinism": {"count": 8, "words": 9},
    "Arabic": {"count": 10, "words": 11},
}

_ANNOTATION_SEPARATOR = re.compile(r"\s*[,;]\s*")


def _integer(value: object) -> int:
    if value is None or value == "":
        return 0
    return int(float(value))


def _evaluated_human_rows(sheet: object) -> Iterable[dict[str, object]]:
    """Yield the 68 evaluated Human benchmark rows with stable identifiers."""

    per_decade_position: dict[int, int] = {}
    for row_number in range(3, sheet.max_row + 1):
        year = sheet.cell(row_number, 1).value
        sentence = sheet.cell(row_number, 2).value
        word_count = sheet.cell(row_number, 3).value
        if year is None or sentence is None:
            continue

        year = int(year)
        per_decade_position[year] = per_decade_position.get(year, 0) + 1
        sample_position = per_decade_position[year]
        if word_count is None:
            continue

        yield {
            "row_number": row_number,
            "sentence_id": f"{year}_{sample_position:02d}",
            "year": year,
            "sample_position": sample_position,
            "sentence": str(sentence),
            "word_count": _integer(word_count),
        }


def _annotation_text(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


def _split_annotation_items(value: object) -> list[str]:
    text = _annotation_text(value)
    if text is None or text in {"-", "–", "—"}:
        return []
    return [item.strip() for item in _ANNOTATION_SEPARATOR.split(text) if item.strip()]


def extract_human_word_lists(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
) -> pd.DataFrame:
    """Export the Human benchmark counts and word-list cells without adjudication.

    The ``*_raw`` columns preserve the author-supplied cell text. They are not
    presented as token-aligned annotations because some cell-list lengths differ
    from their reported category counts.
    """

    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook[sheet_name]
    rows: list[dict[str, object]] = []

    for source in _evaluated_human_rows(sheet):
        row_number = int(source["row_number"])
        record: dict[str, object] = {
            "sentence_id": source["sentence_id"],
            "year": source["year"],
            "sample_position": source["sample_position"],
            "workbook_row": row_number,
            "sentence": source["sentence"],
            "word_count": source["word_count"],
        }
        for category, columns in HUMAN_CATEGORY_COLUMNS.items():
            name = category.lower()
            record[f"human_{name}_count"] = _integer(
                sheet.cell(row_number, columns["count"]).value
            )
            record[f"human_{name}_words_raw"] = _annotation_text(
                sheet.cell(row_number, columns["words"]).value
            )
        record["human_notes"] = _annotation_text(sheet.cell(row_number, 12).value)
        rows.append(record)

    result = pd.DataFrame(rows)
    if len(result) != 68:
        raise ValueError(f"Expected 68 evaluated sentences, found {len(result)}.")
    return result


def extract_human_annotation_items(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
) -> pd.DataFrame:
    """Return one row per lexical item written in a Human benchmark word-list cell.

    This is an item-level transcription of the source cells, not a reconstructed
    token-level alignment. Repeated occurrences that were written only once in a
    source cell remain one item here.
    """

    workbook_path = Path(workbook_path)
    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook[sheet_name]
    rows: list[dict[str, object]] = []

    for source in _evaluated_human_rows(sheet):
        row_number = int(source["row_number"])
        human_notes = _annotation_text(sheet.cell(row_number, 12).value)
        for category, columns in HUMAN_CATEGORY_COLUMNS.items():
            raw_value = sheet.cell(row_number, columns["words"]).value
            raw_word_list = _annotation_text(raw_value)
            items = _split_annotation_items(raw_value)
            reported_count = _integer(sheet.cell(row_number, columns["count"]).value)
            difference = reported_count - len(items)
            status = (
                "count_matches_list_length"
                if difference == 0
                else "count_list_disagreement"
            )
            source_cell = f"{get_column_letter(columns['words'])}{row_number}"
            for item_index, item in enumerate(items, start=1):
                rows.append(
                    {
                        "sentence_id": source["sentence_id"],
                        "year": source["year"],
                        "sample_position": source["sample_position"],
                        "workbook_row": row_number,
                        "sentence": source["sentence"],
                        "category": category,
                        "item_index": item_index,
                        "annotated_item": item,
                        "reported_category_count": reported_count,
                        "listed_item_count": len(items),
                        "count_list_difference": difference,
                        "count_list_status": status,
                        "raw_word_list": raw_word_list,
                        "human_notes": human_notes,
                        "source_workbook": workbook_path.name,
                        "source_sheet": sheet_name,
                        "source_cell": source_cell,
                    }
                )

    return pd.DataFrame(rows)


def human_annotation_alignment_issues(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
) -> pd.DataFrame:
    """List count/word-list disagreements that require author adjudication."""

    workbook_path = Path(workbook_path)
    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook[sheet_name]
    rows: list[dict[str, object]] = []

    for source in _evaluated_human_rows(sheet):
        row_number = int(source["row_number"])
        for category, columns in HUMAN_CATEGORY_COLUMNS.items():
            raw_value = sheet.cell(row_number, columns["words"]).value
            items = _split_annotation_items(raw_value)
            reported_count = _integer(sheet.cell(row_number, columns["count"]).value)
            if reported_count == len(items):
                continue
            rows.append(
                {
                    "sentence_id": source["sentence_id"],
                    "year": source["year"],
                    "sample_position": source["sample_position"],
                    "workbook_row": row_number,
                    "sentence": source["sentence"],
                    "category": category,
                    "reported_count": reported_count,
                    "listed_item_count": len(items),
                    "count_list_difference": reported_count - len(items),
                    "raw_word_list": _annotation_text(raw_value),
                    "human_notes": _annotation_text(sheet.cell(row_number, 12).value),
                    "source_workbook": workbook_path.name,
                    "source_sheet": sheet_name,
                    "count_source_cell": (
                        f"{get_column_letter(columns['count'])}{row_number}"
                    ),
                    "word_list_source_cell": (
                        f"{get_column_letter(columns['words'])}{row_number}"
                    ),
                    "adjudication_status": "needs_author_adjudication",
                    "adjudicated_token_occurrences": None,
                    "adjudication_note": None,
                }
            )

    return pd.DataFrame(rows)


def extract_manual_scores(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
    include_arabic: bool = False,
) -> pd.DataFrame:
    """Extract the 68 fully annotated sentence rows and manual method scores."""

    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook[sheet_name]
    rows: list[dict[str, object]] = []

    for source in _evaluated_human_rows(sheet):
        row_number = int(source["row_number"])
        year = int(source["year"])
        sample_position = int(source["sample_position"])
        sentence = str(source["sentence"])
        word_count = int(source["word_count"])

        gold_anglicism = _integer(sheet.cell(row_number, 4).value)
        gold_gallicism = _integer(sheet.cell(row_number, 6).value)
        gold_latinism = _integer(sheet.cell(row_number, 8).value)
        gold_arabic = _integer(sheet.cell(row_number, 10).value)
        gold_total = gold_anglicism + gold_gallicism + gold_latinism
        if include_arabic:
            gold_total += gold_arabic

        record: dict[str, object] = {
            "sentence_id": f"{year}_{sample_position:02d}",
            "year": year,
            "sample_position": sample_position,
            "workbook_row": row_number,
            "sentence": sentence,
            "word_count": word_count,
            "gold_anglicism": gold_anglicism,
            "gold_gallicism": gold_gallicism,
            "gold_latinism": gold_latinism,
            "gold_arabic": gold_arabic,
            "gold_total_evaluated": gold_total,
            "human_anglicisms_raw": _annotation_text(sheet.cell(row_number, 5).value),
            "human_gallicisms_raw": _annotation_text(sheet.cell(row_number, 7).value),
            "human_latinisms_raw": _annotation_text(sheet.cell(row_number, 9).value),
            "human_arabic_words_raw": _annotation_text(
                sheet.cell(row_number, 11).value
            ),
            "human_notes": _annotation_text(sheet.cell(row_number, 12).value),
        }

        for method, columns in METHOD_COLUMNS.items():
            correct = _integer(sheet.cell(row_number, columns["correct"]).value)
            reported_missed = _integer(
                sheet.cell(row_number, columns["reported_missed"]).value
            )
            extra = _integer(sheet.cell(row_number, columns["extra"]).value)
            wrong = _integer(sheet.cell(row_number, columns["wrong_category"]).value)
            recalculated_missed = gold_total - correct - wrong
            if recalculated_missed < 0:
                raise ValueError(
                    f"Negative recalculated missed count in row {row_number}, method {method}."
                )
            record.update(
                {
                    f"{method}_correct": correct,
                    f"{method}_reported_missed": reported_missed,
                    f"{method}_recalculated_missed": recalculated_missed,
                    f"{method}_extra": extra,
                    f"{method}_wrong_category": wrong,
                    f"{method}_accounting_difference": (
                        reported_missed - recalculated_missed
                    ),
                }
            )
        rows.append(record)

    result = pd.DataFrame(rows)
    if len(result) != 68:
        raise ValueError(f"Expected 68 evaluated sentences, found {len(result)}.")
    return result


def _metrics(tp: int, fp: int, fn: int) -> dict[str, float | int]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def evaluate_manual_scores(
    scores: pd.DataFrame,
    methods: Iterable[str] = METHOD_COLUMNS,
) -> pd.DataFrame:
    """Calculate post-submission accounting checks with a fixed denominator."""

    output: list[dict[str, object]] = []
    for method in methods:
        correct = int(scores[f"{method}_correct"].sum())
        wrong = int(scores[f"{method}_wrong_category"].sum())
        extra = int(scores[f"{method}_extra"].sum())
        missed = int(scores[f"{method}_recalculated_missed"].sum())
        reported_missed = int(scores[f"{method}_reported_missed"].sum())

        detection = _metrics(tp=correct + wrong, fp=extra, fn=missed)
        strict = _metrics(tp=correct, fp=extra + wrong, fn=missed + wrong)

        for task, values in (("detection", detection), ("strict_category", strict)):
            output.append(
                {
                    "method": method,
                    "task": task,
                    **values,
                    "correct_category": correct,
                    "wrong_category": wrong,
                    "extra_prediction": extra,
                    "missed_recalculated": missed,
                    "missed_reported": reported_missed,
                    "missed_accounting_difference": reported_missed - missed,
                }
            )
    return pd.DataFrame(output)
