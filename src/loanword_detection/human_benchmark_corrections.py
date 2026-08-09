"""Reconcile Human benchmark sentence rows with the authoritative summary."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from .benchmark import METHOD_COLUMNS


CATEGORIES = ("Anglicism", "Gallicism", "Latinism", "Arabic")
COUNT_COLUMNS = {
    "Anglicism": "human_anglicism_count",
    "Gallicism": "human_gallicism_count",
    "Latinism": "human_latinism_count",
    "Arabic": "human_arabic_count",
}
GOLD_COLUMNS = {
    "Anglicism": "gold_anglicism",
    "Gallicism": "gold_gallicism",
    "Latinism": "gold_latinism",
    "Arabic": "gold_arabic",
}
WORD_COLUMNS = {
    "Anglicism": "human_anglicism_words_raw",
    "Gallicism": "human_gallicism_words_raw",
    "Latinism": "human_latinism_words_raw",
    "Arabic": "human_arabic_words_raw",
}
SUMMARY_COLUMNS = {
    "Anglicism": (4, "anglicism"),
    "Gallicism": (5, "gallicism"),
    "Latinism": (6, "latinism"),
    "Arabic": (7, "arabic_origin"),
}
REQUIRED_RECONCILIATION_COLUMNS = {
    "correction_id",
    "sentence_id",
    "year",
    "sample_position",
    "workbook_row",
    "category",
    "sentence_row_count",
    "authoritative_count",
    "count_difference",
    "sentence_row_word_list",
    "authoritative_occurrences",
    "reconciliation_reason",
    "authority_status",
    "confirmed_by",
    "confirmation_date",
    "source_workbook",
    "source_sheet",
    "row_count_source_cell",
    "row_word_list_source_cell",
    "summary_count_source_cell",
}


def extract_authoritative_summary(
    workbook_path: str | Path,
    sheet_name: str = "Human Benchmark",
) -> pd.DataFrame:
    """Extract the authoritative decade summary from rows 92–108."""

    workbook = load_workbook(workbook_path, data_only=True, read_only=True)
    sheet = workbook[sheet_name]
    expected_headers = {
        2: "Year",
        3: "Full",
        4: "Anglicisms total",
        5: "Gallicisms total",
        6: "Latinisms total",
        7: "Arabic Origintotal",
    }
    for column, expected in expected_headers.items():
        if sheet.cell(91, column).value != expected:
            raise ValueError(
                f"Unexpected Human benchmark summary header in row 91, column {column}."
            )

    rows: list[dict[str, int]] = []
    for row_number, expected_year in zip(range(92, 109), range(1860, 2030, 10), strict=True):
        year = int(sheet.cell(row_number, 2).value)
        if year != expected_year:
            raise ValueError(
                f"Unexpected year in Human Benchmark!B{row_number}: {year}."
            )
        row = {
            "year": year,
            "full_tokens": int(sheet.cell(row_number, 3).value),
        }
        for _, (column, output_name) in SUMMARY_COLUMNS.items():
            row[output_name] = int(sheet.cell(row_number, column).value or 0)
        row["authoritative_total"] = sum(
            row[output_name] for _, output_name in SUMMARY_COLUMNS.values()
        )
        rows.append(row)
    return pd.DataFrame(rows)


def load_authoritative_reconciliation(path: str | Path) -> pd.DataFrame:
    """Read and validate the author-confirmed reconciliation record."""

    reconciliation = pd.read_csv(path)
    missing = REQUIRED_RECONCILIATION_COLUMNS.difference(reconciliation.columns)
    if missing:
        raise ValueError(
            f"Human benchmark reconciliation is missing columns: {sorted(missing)}"
        )
    if reconciliation.empty:
        raise ValueError("Human benchmark reconciliation file is empty.")
    if reconciliation["correction_id"].duplicated().any():
        raise ValueError("Human benchmark correction IDs must be unique.")
    if not reconciliation["category"].isin(CATEGORIES).all():
        invalid = sorted(
            set(
                reconciliation.loc[
                    ~reconciliation["category"].isin(CATEGORIES),
                    "category",
                ]
            )
        )
        raise ValueError(f"Unsupported Human benchmark categories: {invalid}")
    if set(reconciliation["authority_status"]) != {
        "authoritative_workbook_summary_confirmed"
    }:
        raise ValueError("Every reconciliation must use the authoritative summary.")
    expected_difference = (
        reconciliation["authoritative_count"]
        - reconciliation["sentence_row_count"]
    )
    if not expected_difference.equals(reconciliation["count_difference"]):
        raise ValueError("A reconciliation has an inconsistent count difference.")
    return reconciliation


def build_authoritative_totals(
    sentence_rows: pd.DataFrame,
    summary: pd.DataFrame,
    reconciliation: pd.DataFrame,
) -> pd.DataFrame:
    """Reconcile sentence-row subtotals to the workbook's authoritative summary."""

    source_by_sentence = sentence_rows.set_index("sentence_id")
    for correction in reconciliation.itertuples(index=False):
        if correction.sentence_id not in source_by_sentence.index:
            raise ValueError(
                f"Reconciliation refers to unknown sentence {correction.sentence_id}."
            )
        source = source_by_sentence.loc[correction.sentence_id]
        for field in ("year", "sample_position", "workbook_row"):
            if int(getattr(correction, field)) != int(source[field]):
                raise ValueError(
                    f"Correction {correction.correction_id} does not match source {field}."
                )
        category = correction.category
        if int(correction.sentence_row_count) != int(source[COUNT_COLUMNS[category]]):
            raise ValueError(
                f"Correction {correction.correction_id} does not match the sentence-row count."
            )
        if str(correction.sentence_row_word_list) != str(source[WORD_COLUMNS[category]]):
            raise ValueError(
                f"Correction {correction.correction_id} does not match the source word list."
            )
        occurrences = [
            item.strip()
            for item in str(correction.authoritative_occurrences).split(";")
            if item.strip()
        ]
        if len(occurrences) != int(correction.authoritative_count):
            raise ValueError(
                f"Correction {correction.correction_id} does not list every occurrence."
            )

    rows: list[dict[str, int | str]] = []
    for category in CATEGORIES:
        sentence_total = int(sentence_rows[COUNT_COLUMNS[category]].sum())
        _, summary_column = SUMMARY_COLUMNS[category]
        authoritative_total = int(summary[summary_column].sum())
        difference = authoritative_total - sentence_total
        recorded_difference = int(
            reconciliation.loc[
                reconciliation["category"] == category,
                "count_difference",
            ].sum()
        )
        if difference != recorded_difference:
            raise ValueError(
                f"The {category} reconciliation does not explain the summary difference."
            )
        summary_letter = {
            "Anglicism": "D",
            "Gallicism": "E",
            "Latinism": "F",
            "Arabic": "G",
        }[category]
        rows.append(
            {
                "category": category,
                "sentence_row_total": sentence_total,
                "authoritative_total": authoritative_total,
                "count_difference": difference,
                "summary_source_range": f"{summary_letter}92:{summary_letter}108",
            }
        )
    return pd.DataFrame(rows)


def apply_authoritative_reconciliation(
    scores: pd.DataFrame,
    reconciliation: pd.DataFrame,
    *,
    include_arabic: bool = False,
) -> pd.DataFrame:
    """Return benchmark scores using 148 as the authoritative evaluated total."""

    output = scores.copy()
    for category, column in GOLD_COLUMNS.items():
        output[f"sentence_row_{column}"] = output[column]
    output["sentence_row_gold_total_evaluated"] = output["gold_total_evaluated"]
    output["authoritative_reconciled_occurrences"] = None
    output["gold_count_provenance"] = (
        "authoritative_summary_agrees_with_sentence_row"
    )

    for correction in reconciliation.itertuples(index=False):
        mask = output["sentence_id"] == correction.sentence_id
        if int(mask.sum()) != 1:
            raise ValueError(
                f"Expected one score row for {correction.sentence_id}, found {int(mask.sum())}."
            )
        gold_column = GOLD_COLUMNS[correction.category]
        output.loc[mask, gold_column] = int(correction.authoritative_count)
        output.loc[mask, "authoritative_reconciled_occurrences"] = (
            correction.authoritative_occurrences
        )
        output.loc[mask, "gold_count_provenance"] = (
            "authoritative_workbook_summary_reconciled"
        )

    evaluated_columns = ["gold_anglicism", "gold_gallicism", "gold_latinism"]
    if include_arabic:
        evaluated_columns.append("gold_arabic")
    output["gold_total_evaluated"] = output[evaluated_columns].sum(axis=1)

    for method in METHOD_COLUMNS:
        recalculated = (
            output["gold_total_evaluated"]
            - output[f"{method}_correct"]
            - output[f"{method}_wrong_category"]
        )
        if (recalculated < 0).any():
            raise ValueError(f"Negative authoritative missing count for {method}.")
        output[f"{method}_recalculated_missed"] = recalculated
        output[f"{method}_accounting_difference"] = (
            output[f"{method}_reported_missed"] - recalculated
        )
    return output
