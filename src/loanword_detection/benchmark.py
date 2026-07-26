"""Extraction and evaluation helpers for the manually scored benchmark workbook."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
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


def _integer(value: object) -> int:
    if value is None or value == "":
        return 0
    return int(float(value))


def extract_manual_scores(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
    include_arabic: bool = False,
) -> pd.DataFrame:
    """Extract the 68 fully annotated sentence rows and manual method scores."""

    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook[sheet_name]
    rows: list[dict[str, object]] = []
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
        include = word_count is not None
        if not include:
            continue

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
            "sentence": str(sentence),
            "word_count": _integer(word_count),
            "gold_anglicism": gold_anglicism,
            "gold_gallicism": gold_gallicism,
            "gold_latinism": gold_latinism,
            "gold_arabic": gold_arabic,
            "gold_total_evaluated": gold_total,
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
    """Calculate detection and strict category metrics with a fixed gold denominator."""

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
