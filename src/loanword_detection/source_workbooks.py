"""Load and validate the author-supplied source workbooks."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DECADES = tuple(range(1860, 2030, 10))
EXPECTED_SENTENCE_COUNTS = {year: (444 if year == 1940 else 750) for year in DECADES}
LEMMA_COLUMNS = (
    "lemma",
    "pos",
    "frequency",
    "classified_lemma",
    "class",
    "source",
    "reason",
)
CLASS_MAP = {
    "anglicism": "anglicism",
    "gallicism": "gallicism",
    "latinism": "latinism",
    "arabic": "arabic",
    "arabic origin": "arabic",
    "none": "none",
    "uncertain": "uncertain",
}


def _normalize_text(value: object) -> str:
    return str(value).strip().casefold()


def _normalize_exported_sentence(value: object) -> str:
    text = str(value).strip()
    if len(text) >= 2 and text.startswith('"') and text.endswith('"'):
        text = text[1:-1]
    return text.replace('""', '"')


def load_corrected_sentences(path: str | Path) -> pd.DataFrame:
    """Return all corrected sentences with stable row-order identifiers."""

    path = Path(path)
    excel = pd.ExcelFile(path)
    expected_sheets = [str(year) for year in DECADES]
    if excel.sheet_names != expected_sheets:
        raise ValueError(f"Unexpected corrected-sentence sheets: {excel.sheet_names}")

    frames: list[pd.DataFrame] = []
    for year in DECADES:
        frame = pd.read_excel(path, sheet_name=str(year))
        if list(frame.columns) != ["sentence"]:
            raise ValueError(f"Sheet {year} must contain only a 'sentence' column.")
        if frame["sentence"].isna().any():
            raise ValueError(f"Sheet {year} contains missing sentences.")
        expected = EXPECTED_SENTENCE_COUNTS[year]
        if len(frame) != expected:
            raise ValueError(f"Sheet {year} has {len(frame)} rows; expected {expected}.")
        selected = frame.copy()
        selected.insert(0, "decade", year)
        selected.insert(
            1,
            "sentence_id",
            [f"{year}_{index:04d}" for index in range(1, len(selected) + 1)],
        )
        frames.append(selected)
    return pd.concat(frames, ignore_index=True)


def validate_corrected_sentence_export(
    corrected_path: str | Path,
    master_path: str | Path,
) -> list[str]:
    """Check that the standalone workbook matches the master's corrected columns."""

    problems: list[str] = []
    corrected = pd.read_excel(corrected_path, sheet_name=None)
    master = pd.read_excel(master_path, sheet_name=None)
    for year in DECADES:
        sheet = str(year)
        master_columns = [
            column
            for column in master[sheet].columns
            if "corrected sentence" in str(column).strip().casefold().replace("rrr", "rr")
        ]
        if len(master_columns) != 1:
            problems.append(f"Could not identify one corrected-sentence column in {sheet}")
            continue
        left = corrected[sheet]["sentence"].map(_normalize_exported_sentence).reset_index(drop=True)
        right = (
            master[sheet][master_columns[0]]
            .iloc[: len(left)]
            .map(_normalize_exported_sentence)
            .reset_index(drop=True)
        )
        mismatches = int((left != right).sum())
        if mismatches:
            problems.append(f"Corrected-sentence export differs in {sheet}: {mismatches} rows")
    return problems


def load_lemma_classifications(path: str | Path) -> pd.DataFrame:
    """Return a flat, validated view of all decade-level lemma classifications."""

    path = Path(path)
    excel = pd.ExcelFile(path)
    expected_sheets = [str(year) for year in DECADES]
    if excel.sheet_names != expected_sheets:
        raise ValueError(f"Unexpected lemma sheets: {excel.sheet_names}")

    frames: list[pd.DataFrame] = []
    for year in DECADES:
        frame = pd.read_excel(path, sheet_name=str(year))
        if len(frame.columns) != len(LEMMA_COLUMNS):
            raise ValueError(f"Sheet {year} has unexpected columns: {list(frame.columns)}")
        frame.columns = list(LEMMA_COLUMNS)
        if frame[["pos", "frequency", "class", "source"]].isna().any().any():
            raise ValueError(f"Sheet {year} has missing required values.")
        frame["frequency"] = pd.to_numeric(frame["frequency"], errors="raise")
        if (frame["frequency"] <= 0).any():
            raise ValueError(f"Sheet {year} contains non-positive frequencies.")
        if frame.duplicated(["lemma", "pos"]).any():
            raise ValueError(f"Sheet {year} contains duplicate lemma-POS rows.")
        normalized_classes = frame["class"].map(_normalize_text)
        unknown = sorted(set(normalized_classes).difference(CLASS_MAP))
        if unknown:
            raise ValueError(f"Sheet {year} has unknown classes: {unknown}")
        frame["category"] = normalized_classes.map(CLASS_MAP)
        frame["classification_aligned"] = (
            frame["lemma"].notna()
            & frame["classified_lemma"].notna()
            & (
                frame["lemma"].map(_normalize_text)
                == frame["classified_lemma"].map(_normalize_text)
            )
        )
        frame.insert(0, "decade", year)
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def lemma_workbook_summary(path: str | Path) -> dict[str, int]:
    """Return key report and data-quality invariants."""

    frame = load_lemma_classifications(path)
    class_counts = frame.groupby(["lemma", "pos"])["category"].nunique()
    return {
        "decade_specific_rows": len(frame),
        "unique_lemma_pos_units": len(frame[["lemma", "pos"]].drop_duplicates()),
        "nonblank_unique_lemma_pos_units": len(
            frame.dropna(subset=["lemma"])[["lemma", "pos"]].drop_duplicates()
        ),
        "unusable_or_misaligned_rows": int((~frame["classification_aligned"]).sum()),
        "inconsistent_lemma_pos_classes": int((class_counts > 1).sum()),
    }


def lemma_quality_issues(path: str | Path) -> pd.DataFrame:
    """Return row-level flags without changing the historical source data."""

    frame = load_lemma_classifications(path)
    inconsistent_keys = set(
        frame.groupby(["lemma", "pos"], dropna=False)["category"]
        .nunique()
        .loc[lambda counts: counts > 1]
        .index
    )

    def issues(row: pd.Series) -> str:
        flags: list[str] = []
        if pd.isna(row["lemma"]) or pd.isna(row["classified_lemma"]):
            flags.append("blank_lemma")
        elif not row["classification_aligned"]:
            flags.append("returned_lemma_mismatch")
        if (row["lemma"], row["pos"]) in inconsistent_keys:
            flags.append("inconsistent_class_across_decades")
        return ";".join(flags)

    frame = frame.copy()
    frame["quality_issue"] = frame.apply(issues, axis=1)
    columns = [
        "decade",
        "lemma",
        "pos",
        "frequency",
        "classified_lemma",
        "category",
        "source",
        "reason",
        "quality_issue",
    ]
    return frame.loc[frame["quality_issue"] != "", columns].reset_index(drop=True)


def extract_lemma_trends(
    lemma_path: str | Path,
    normalized_trends_path: str | Path,
    *,
    alignment_policy: str = "as_stored",
) -> pd.DataFrame:
    """Calculate token-normalized lemma-frequency trends.

    ``as_stored`` reproduces the row-wise historical workbook. ``aligned_only``
    excludes rows where the classifier-returned lemma does not match the input.
    """

    if alignment_policy not in {"as_stored", "aligned_only"}:
        raise ValueError("alignment_policy must be 'as_stored' or 'aligned_only'")
    frame = load_lemma_classifications(lemma_path)
    if alignment_policy == "aligned_only":
        frame = frame[frame["classification_aligned"]].copy()

    tokens = (
        pd.read_csv(normalized_trends_path)
        .drop_duplicates("year")
        .set_index("year")["tokens"]
        .astype(int)
    )
    rows: list[dict[str, object]] = []
    for year in DECADES:
        decade = frame[frame["decade"] == year]
        for category in ("anglicism", "gallicism", "latinism", "arabic"):
            occurrences = int(
                decade.loc[decade["category"] == category, "frequency"].sum()
            )
            token_count = int(tokens.loc[year])
            rows.append(
                {
                    "year": year,
                    "method": "lemma_frequency",
                    "category": category,
                    "alignment_policy": alignment_policy,
                    "token_occurrences": occurrences,
                    "tokens": token_count,
                    "rate_per_1000_tokens": occurrences / token_count * 1000,
                }
            )
    result = pd.DataFrame(rows)
    result["relative_change_vs_1860"] = result.groupby("category")[
        "rate_per_1000_tokens"
    ].transform(
        lambda values: values / values.iloc[0] - 1
        if values.iloc[0]
        else float("nan")
    )
    return result


def build_figure4_table(
    lemma_path: str | Path,
    normalized_trends_path: str | Path,
) -> pd.DataFrame:
    """Build the report's GPT batch-50 versus lemma-frequency comparison."""

    normalized = pd.read_csv(normalized_trends_path)
    gpt = normalized[
        (normalized["method"] == "gpt_5_5_batch_50")
        & normalized["category"].isin(["anglicism", "gallicism", "latinism"])
    ].copy()
    gpt["relative_change_vs_1860"] = gpt.groupby("category")[
        "rate_per_1000_tokens"
    ].transform(lambda values: values / values.iloc[0] - 1)
    gpt = gpt[["year", "method", "category", "relative_change_vs_1860"]]
    gpt["source"] = "dldh_master_analysis.xlsx"
    gpt["alignment_policy"] = "not_applicable"

    lemma = extract_lemma_trends(
        lemma_path, normalized_trends_path, alignment_policy="as_stored"
    )
    lemma = lemma[lemma["category"].isin(["anglicism", "gallicism", "latinism"])]
    lemma = lemma[["year", "method", "category", "relative_change_vs_1860", "alignment_policy"]]
    lemma["source"] = "lemma_frequency_data.xlsx"
    return (
        pd.concat([gpt, lemma], ignore_index=True)
        .sort_values(["method", "category", "year"])
        .reset_index(drop=True)
    )
