"""Helpers for clean class normalisation and decade-level trend tables."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

CLASS_MAPPING = {
    "": "none",
    "none": "none",
    "nan": "none",
    "null": "none",
    "anglicism": "anglicism",
    "angelicism": "anglicism",
    "anglicisim": "anglicism",
    "english": "anglicism",
    "gallicism": "gallicism",
    "galicism": "gallicism",
    "galiciam": "gallicism",
    "gallicisim": "gallicism",
    "french": "gallicism",
    "latinism": "latinism",
    "latinicism": "latinism",
    "latin": "latinism",
    "arabic": "arabic",
    "arabism": "arabic",
    "arabicism": "arabic",
    "arabicorigin": "arabic",
    "uncertain": "uncertain",
    "uncertian": "uncertain",
    "unclear": "uncertain",
    "unknown": "uncertain",
}
ALLOWED_CLASSES = {"none", "anglicism", "gallicism", "latinism", "arabic", "uncertain"}


def clean_text(value: object) -> str:
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip())


def normalize_class(value: object) -> str:
    compact = re.sub(r"[\s_-]+", "", clean_text(value).casefold())
    normalized = CLASS_MAPPING.get(compact, compact)
    if normalized not in ALLOWED_CLASSES:
        raise ValueError(f"Unknown class value: {value!r}")
    return normalized


def load_classified_workbook(path: str | Path) -> pd.DataFrame:
    """Load decade sheets while resolving duplicate lemma columns."""

    path = Path(path)
    excel = pd.ExcelFile(path)
    frames: list[pd.DataFrame] = []

    for sheet in excel.sheet_names:
        if not str(sheet).isdigit():
            continue
        frame = pd.read_excel(path, sheet_name=sheet)
        frame.columns = [clean_text(column).casefold() for column in frame.columns]
        lemma_columns = [col for col in frame.columns if col == "lemma" or col.startswith("lemma.")]
        required = {"pos", "frequency", "class", "source", "reason"}
        if not lemma_columns or not required.issubset(frame.columns):
            continue

        first = frame[lemma_columns[0]].map(clean_text)
        if len(lemma_columns) >= 2:
            second = frame[lemma_columns[1]].map(clean_text)
            lemma = second.where(second != "", first)
        else:
            lemma = first

        cleaned = pd.DataFrame(
            {
                "decade": int(sheet),
                "lemma": lemma,
                "pos": frame["pos"].map(clean_text),
                "frequency": pd.to_numeric(frame["frequency"], errors="raise"),
                "class": frame["class"].map(normalize_class),
                "source": frame["source"].map(clean_text),
                "reason": frame["reason"].map(clean_text),
            }
        )
        frames.append(cleaned[cleaned["lemma"] != ""])

    if not frames:
        raise ValueError("No usable decade sheets were found.")
    return pd.concat(frames, ignore_index=True)


def class_totals(data: pd.DataFrame, only_repeated_lemmas: bool = False) -> pd.DataFrame:
    """Create decade x class token-frequency totals."""

    filtered = data[data["class"].isin({"anglicism", "gallicism", "latinism", "arabic"})]
    if only_repeated_lemmas:
        decades_per_lemma = filtered.groupby("lemma")["decade"].nunique()
        filtered = filtered[filtered["lemma"].isin(decades_per_lemma[decades_per_lemma >= 2].index)]

    return (
        filtered.groupby(["decade", "class"], as_index=False)["frequency"]
        .sum()
        .pivot(index="decade", columns="class", values="frequency")
        .fillna(0)
        .reset_index()
    )
