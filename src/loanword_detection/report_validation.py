"""Checks for numerical and formula invariants stated in the final report."""

from __future__ import annotations

from pathlib import Path
import re

from openpyxl import load_workbook

from .benchmark import extract_manual_scores
from .human_benchmark_corrections import extract_authoritative_summary

EXPECTED_DECADES = tuple(range(1860, 2030, 10))
EXPECTED_SENTENCES = 12_444
EXPECTED_TOKENS = 369_467
EXPECTED_BENCHMARK_SENTENCES = 68
EXPECTED_BENCHMARK_SENTENCE_ROW_TOTAL = 147
EXPECTED_BENCHMARK_AUTHORITATIVE_TOTAL = 148
CELL_REF = re.compile(r"(?<![A-Z0-9_])\$?([A-Z]{1,3})\$?([0-9]+)")


def workbook_sample_totals(path: str | Path) -> tuple[int, int]:
    # Artifact-tool exports may omit cached worksheet dimensions, so normal
    # mode is required for reliable max_row values.
    workbook = load_workbook(path, data_only=True, read_only=False)
    sentence_total = 0
    token_total = 0
    for year in EXPECTED_DECADES:
        sheet = workbook[str(year)]
        headers = {
            str(cell.value).strip().casefold(): cell.column
            for cell in sheet[1]
            if cell.value is not None
        }
        sentence_column = headers["sentence"]
        word_column = headers.get("word_count", headers.get("word count"))
        if word_column is None:
            raise ValueError(f"No word-count column in sheet {year}")
        for row in range(2, sheet.max_row + 1):
            if sheet.cell(row, sentence_column).value is None:
                continue
            sentence_total += 1
            token_total += int(sheet.cell(row, word_column).value)
    return sentence_total, token_total


def workbook_formula_problems(path: str | Path) -> list[str]:
    workbook = load_workbook(path, data_only=False, read_only=False)
    problems: list[str] = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows():
            for cell in row:
                value = cell.value
                if not isinstance(value, str) or not value.startswith("="):
                    continue
                if "#REF!" in value.upper():
                    problems.append(f"Broken reference in {sheet.title}!{cell.coordinate}")
                referenced = {
                    f"{column}{row_number}"
                    for column, row_number in CELL_REF.findall(value.upper())
                }
                if cell.coordinate.upper() in referenced:
                    problems.append(f"Direct self-reference in {sheet.title}!{cell.coordinate}")
    return problems


def validate_report_workbook(path: str | Path) -> list[str]:
    problems = workbook_formula_problems(path)
    sentences, tokens = workbook_sample_totals(path)
    if sentences != EXPECTED_SENTENCES:
        problems.append(f"Workbook has {sentences} sentences; expected {EXPECTED_SENTENCES}")
    if tokens != EXPECTED_TOKENS:
        problems.append(f"Workbook has {tokens} tokens; expected {EXPECTED_TOKENS}")
    scores = extract_manual_scores(path, include_arabic=False)
    if len(scores) != EXPECTED_BENCHMARK_SENTENCES:
        problems.append(
            f"Benchmark has {len(scores)} sentences; expected {EXPECTED_BENCHMARK_SENTENCES}"
        )
    gold = int(scores["gold_total_evaluated"].sum())
    if gold != EXPECTED_BENCHMARK_SENTENCE_ROW_TOTAL:
        problems.append(
            f"Human benchmark sentence rows have {gold} evaluated occurrences; "
            f"expected {EXPECTED_BENCHMARK_SENTENCE_ROW_TOTAL}"
        )
    summary = extract_authoritative_summary(path)
    authoritative = int(
        summary[["anglicism", "gallicism", "latinism"]].sum().sum()
    )
    if authoritative != EXPECTED_BENCHMARK_AUTHORITATIVE_TOTAL:
        problems.append(
            f"Human benchmark summary has {authoritative} evaluated occurrences; "
            f"expected {EXPECTED_BENCHMARK_AUTHORITATIVE_TOTAL}"
        )
    return problems
