"""Extract normalized historical trend tables from the project workbook."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


def extract_normalized_trends(workbook_path: str | Path) -> pd.DataFrame:
    """Return tidy rates per 1,000 tokens for the LLM and dictionary methods."""

    workbook = load_workbook(workbook_path, data_only=True, read_only=False)
    sheet = workbook["General"]
    rows: list[dict[str, object]] = []

    # Historical LLM table in the supplied workbook.
    for row_number in range(47, 64):
        year = int(sheet.cell(row_number, 1).value)
        tokens = int(sheet.cell(row_number, 2).value)
        for category, column in {
            "anglicism": 6,
            "gallicism": 7,
            "latinism": 8,
        }.items():
            rows.append(
                {
                    "year": year,
                    "method": "gpt_5_5_batch_50",
                    "category": category,
                    "tokens": tokens,
                    "rate_per_1000_tokens": float(sheet.cell(row_number, column).value),
                }
            )

    # Kaikki dictionary pipeline table in the supplied workbook.
    for row_number in range(67, 84):
        year = int(sheet.cell(row_number, 1).value)
        tokens = int(sheet.cell(row_number, 2).value)
        for category, column in {
            "gallicism": 7,
            "anglicism": 8,
            "latinism": 9,
            "arabic": 10,
        }.items():
            rows.append(
                {
                    "year": year,
                    "method": "dictionary_exact",
                    "category": category,
                    "tokens": tokens,
                    "rate_per_1000_tokens": float(sheet.cell(row_number, column).value),
                }
            )

    return pd.DataFrame(rows).sort_values(["category", "method", "year"]).reset_index(drop=True)
