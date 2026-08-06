from pathlib import Path

from loanword_detection.report_validation import (
    workbook_sample_totals,
    validate_report_workbook,
)

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "data/processed/dldh_master_analysis.xlsx"


def test_report_workbook_invariants():
    assert workbook_sample_totals(WORKBOOK) == (12_444, 369_467)
    assert validate_report_workbook(WORKBOOK) == []
