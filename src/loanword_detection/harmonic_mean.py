"""Reproduce the paper's Harmonic Mean results from the historical workbook."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import pandas as pd
from openpyxl import load_workbook

from .terminology import METHOD_LABELS


DECADES = tuple(range(1860, 2030, 10))

# Column numbers are one-based and refer to Tabelle3. Each method block stores
# exact match, missing, false positive ("Too Much"), and category error.
METHOD_COLUMNS: Mapping[str, tuple[int, int, int, int]] = {
    "gpt_5_5_single": (16, 17, 18, 19),
    "lemma_frequency": (21, 22, 23, 24),
    "gpt_5_5_batch_50": (1, 2, 3, 4),
    "gpt_5_4_mini_single": (11, 12, 13, 14),
    "dictionary_exact": (6, 7, 8, 9),
}

# Precision displayed in the submitted paper's Harmonic Mean table.
PAPER_DECIMAL_PLACES: Mapping[str, int] = {
    "gpt_5_5_single": 2,
    "lemma_frequency": 2,
    "gpt_5_5_batch_50": 0,
    "gpt_5_4_mini_single": 2,
    "dictionary_exact": 0,
}


def _integer(value: object, *, cell: str) -> int:
    if value is None or value == "":
        return 0
    try:
        return int(float(value))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Expected an integer-compatible value in {cell}: {value!r}") from exc


def _harmonic_mean(exact: int, missing: int, false_positive: int, category_error: int) -> tuple[float, float, float]:
    precision_denominator = exact + false_positive + category_error
    recall_denominator = exact + missing + category_error
    precision = exact / precision_denominator if precision_denominator else 0.0
    recall = exact / recall_denominator if recall_denominator else 0.0
    harmonic = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )
    return precision, recall, harmonic


def extract_harmonic_mean_by_decade(workbook_path: str | Path) -> pd.DataFrame:
    """Extract method outcomes and recompute every decade-level Harmonic Mean.

    The historical workbook stores 17 decade rows in ``Tabelle3!73:89``.
    Undefined precision/recall cases are represented as zero, matching the
    workbook's macro-average treatment for the two sparse methods.
    """

    workbook = load_workbook(workbook_path, data_only=True, read_only=True)
    if "Tabelle3" not in workbook.sheetnames:
        raise ValueError("Historical calculation workbook is missing Tabelle3.")
    sheet = workbook["Tabelle3"]
    rows: list[dict[str, object]] = []

    for row_number, expected_year in zip(range(73, 90), DECADES, strict=True):
        year = _integer(sheet.cell(row_number, 5).value, cell=f"Tabelle3!E{row_number}")
        if year != expected_year:
            raise ValueError(
                f"Unexpected year in Tabelle3!E{row_number}: {year}; expected {expected_year}."
            )
        for method_id, columns in METHOD_COLUMNS.items():
            values = [
                _integer(
                    sheet.cell(row_number, column).value,
                    cell=f"Tabelle3!{sheet.cell(row_number, column).coordinate}",
                )
                for column in columns
            ]
            exact, missing, false_positive, category_error = values
            precision, recall, harmonic = _harmonic_mean(*values)
            rows.append(
                {
                    "method_id": method_id,
                    "method": METHOD_LABELS[method_id],
                    "year": year,
                    "exact_match": exact,
                    "missing": missing,
                    "false_positive": false_positive,
                    "category_error": category_error,
                    "exact_match_precision": precision,
                    "exact_match_recall": recall,
                    "harmonic_mean": harmonic,
                }
            )

    return pd.DataFrame(rows)


def extract_harmonic_mean_gold_summary(workbook_path: str | Path) -> pd.DataFrame:
    """Export the historical ``Harmonic Mean`` sheet's Gold Standard summary.

    This is independent source evidence matching the authoritative Human benchmark
    decade summary. Both workbooks record the reconciled 1880 Latinism total.
    """

    workbook = load_workbook(workbook_path, data_only=True, read_only=True)
    if "Harmonic Mean" not in workbook.sheetnames:
        raise ValueError("Historical calculation workbook is missing Harmonic Mean.")
    sheet = workbook["Harmonic Mean"]
    rows: list[dict[str, int]] = []
    for row_number, expected_year in zip(range(2, 19), DECADES, strict=True):
        values = [
            _integer(
                sheet.cell(row_number, column).value,
                cell=f"Harmonic Mean!{sheet.cell(row_number, column).coordinate}",
            )
            for column in range(1, 8)
        ]
        year, full_tokens, anglicism, gallicism, latinism, arabic_origin, gold_standard = values
        if year != expected_year:
            raise ValueError(
                f"Unexpected year in Harmonic Mean!A{row_number}: {year}; expected {expected_year}."
            )
        if gold_standard != anglicism + gallicism + latinism + arabic_origin:
            raise ValueError(f"Gold Standard total does not reconcile in Harmonic Mean row {row_number}.")
        rows.append(
            {
                "year": year,
                "full_tokens": full_tokens,
                "anglicism": anglicism,
                "gallicism": gallicism,
                "latinism": latinism,
                "arabic_origin": arabic_origin,
                "gold_standard": gold_standard,
            }
        )
    return pd.DataFrame(rows)


def reproduce_reported_harmonic_mean(
    by_decade: pd.DataFrame,
    reported: pd.DataFrame,
) -> pd.DataFrame:
    """Macro-average 17 decades and compare with the paper's displayed values."""

    computed = (
        by_decade.groupby(["method_id", "method"], sort=False)["harmonic_mean"]
        .mean()
        .mul(100)
        .rename("computed_harmonic_mean_percent")
        .reset_index()
    )
    paper = reported.rename(
        columns={"harmonic_mean_percent": "paper_harmonic_mean_percent"}
    )
    output = computed.merge(paper, on=["method_id", "method"], how="left", validate="one_to_one")
    if output["paper_harmonic_mean_percent"].isna().any():
        missing = output.loc[
            output["paper_harmonic_mean_percent"].isna(), "method_id"
        ].tolist()
        raise ValueError(f"Missing paper Harmonic Mean values for: {missing}")

    output["paper_decimal_places"] = output["method_id"].map(PAPER_DECIMAL_PLACES)
    output["rounded_computed_percent"] = output.apply(
        lambda row: round(
            float(row["computed_harmonic_mean_percent"]),
            int(row["paper_decimal_places"]),
        ),
        axis=1,
    )
    output["reproduces_paper_value"] = (
        output["rounded_computed_percent"] - output["paper_harmonic_mean_percent"]
    ).abs() < 1e-9
    output["aggregation"] = "macro-average over 17 decades"
    output["zero_division_policy"] = 0
    return output[
        [
            "method_id",
            "method",
            "computed_harmonic_mean_percent",
            "paper_harmonic_mean_percent",
            "paper_decimal_places",
            "rounded_computed_percent",
            "reproduces_paper_value",
            "aggregation",
            "zero_division_policy",
        ]
    ]


def validate_harmonic_mean_workbook(workbook_path: str | Path) -> list[str]:
    """Check the historical workbook labels and calculation-table invariants."""

    problems: list[str] = []
    formulas = load_workbook(workbook_path, data_only=False, read_only=True)
    if "Harmonic Mean" not in formulas.sheetnames:
        return ["Historical calculation workbook is missing Harmonic Mean."]
    if "Tabelle3" not in formulas.sheetnames:
        return ["Historical calculation workbook is missing Tabelle3."]

    sheet = formulas["Harmonic Mean"]
    if sheet["J13"].value != "Exact Match normalized = Harmonic Mean":
        problems.append("Historical workbook does not preserve the Exact Match normalized alias.")
    if sheet["H23"].value != "=2*((F23*G23)/(F23+G23))":
        problems.append("Unexpected Harmonic Mean formula in Harmonic Mean!H23.")
    if sheet["H40"].value != "=AVERAGE(H23:H39)":
        problems.append("Unexpected 17-decade macro-average formula in Harmonic Mean!H40.")

    gold = extract_harmonic_mean_gold_summary(workbook_path)
    totals = gold[["anglicism", "gallicism", "latinism", "arabic_origin", "gold_standard"]].sum()
    expected = {
        "anglicism": 8,
        "gallicism": 62,
        "latinism": 78,
        "arabic_origin": 1,
        "gold_standard": 149,
    }
    if totals.to_dict() != expected:
        problems.append(f"Unexpected historical Gold Standard summary: {totals.to_dict()}")
    return problems
