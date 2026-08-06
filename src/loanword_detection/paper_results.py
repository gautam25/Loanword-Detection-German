"""Extract the Harmonic Mean table from the submitted paper source."""

from __future__ import annotations

from pathlib import Path
import re

import pandas as pd

from .terminology import METHOD_LABELS

PAPER_ROW_LABELS = {
    "GPT-5.5 (small)": "gpt_5_5_single",
    "Lemma Frequency": "lemma_frequency",
    "GPT-5.5 (large)": "gpt_5_5_batch_50",
    "GPT-5.4 mini (small)": "gpt_5_4_mini_single",
    "Kaikki Pipeline": "dictionary_exact",
}

HARMONIC_MEAN_ROW = re.compile(
    r"^[ \t]*(?P<label>[^\n&]+?)[ \t]*&[ \t]*(?P<value>\d+(?:[,.]\d+)?)\\%[ \t]*\\\\",
    re.MULTILINE,
)


def extract_reported_harmonic_mean(path: str | Path) -> pd.DataFrame:
    """Return the five Harmonic Mean values printed in the paper's table."""

    source = Path(path).read_text(encoding="utf-8")
    rows: list[dict[str, object]] = []
    for match in HARMONIC_MEAN_ROW.finditer(source):
        label = match.group("label").strip()
        method_id = PAPER_ROW_LABELS.get(label)
        if method_id is None:
            continue
        rows.append(
            {
                "method_id": method_id,
                "method": METHOD_LABELS[method_id],
                "harmonic_mean_percent": float(match.group("value").replace(",", ".")),
            }
        )

    if len(rows) != len(PAPER_ROW_LABELS):
        found = {row["method_id"] for row in rows}
        missing = sorted(set(PAPER_ROW_LABELS.values()) - found)
        raise ValueError(f"Could not extract every Harmonic Mean row; missing: {missing}")
    return pd.DataFrame(rows)
