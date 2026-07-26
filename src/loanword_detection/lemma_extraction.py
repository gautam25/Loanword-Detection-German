"""spaCy-based lemma extraction from decade-level sentence sheets."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

import pandas as pd

DEFAULT_ALLOWED_POS = {"NOUN", "VERB", "ADJ"}


def load_decade_workbook(path: str | Path) -> pd.DataFrame:
    """Load all numeric decade sheets into one sentence table."""

    path = Path(path)
    excel = pd.ExcelFile(path)
    frames: list[pd.DataFrame] = []

    for sheet in excel.sheet_names:
        if not str(sheet).isdigit():
            continue
        frame = pd.read_excel(path, sheet_name=sheet)
        if frame.empty:
            continue
        sentence_col = next(
            (col for col in frame.columns if str(col).strip().lower() == "sentence"),
            frame.columns[0],
        )
        selected = frame[[sentence_col]].rename(columns={sentence_col: "sentence"})
        selected = selected.dropna(subset=["sentence"]).copy()
        selected.insert(0, "decade", int(sheet))
        selected.insert(
            1,
            "sentence_id",
            [f"{sheet}_{index:04d}" for index in range(1, len(selected) + 1)],
        )
        frames.append(selected)

    if not frames:
        raise ValueError("No numeric decade sheets with sentences were found.")
    return pd.concat(frames, ignore_index=True)


def extract_lemma_frequencies(
    sentences: pd.DataFrame,
    nlp,
    allowed_pos: Iterable[str] = DEFAULT_ALLOWED_POS,
    exclude_named_entities: bool = True,
    batch_size: int = 64,
) -> pd.DataFrame:
    """Extract decade-level lemma token frequencies with ``nlp.pipe``."""

    required = {"decade", "sentence"}
    missing = required.difference(sentences.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    allowed_pos = set(allowed_pos)
    frequency: Counter[tuple[int, str]] = Counter()
    pos_frequency: defaultdict[tuple[int, str], Counter[str]] = defaultdict(Counter)

    records = sentences.dropna(subset=["sentence"])[["decade", "sentence"]]
    docs = nlp.pipe(records["sentence"].astype(str).tolist(), batch_size=batch_size)

    for (decade, _), doc in zip(records.itertuples(index=False, name=None), docs):
        for token in doc:
            if not token.is_alpha:
                continue
            if exclude_named_entities and token.ent_type_:
                continue
            if token.pos_ not in allowed_pos:
                continue
            lemma = token.lemma_.casefold().strip()
            if not lemma:
                continue
            key = (int(decade), lemma)
            frequency[key] += 1
            pos_frequency[key][token.pos_] += 1

    rows: list[dict[str, object]] = []
    for (decade, lemma), count in frequency.items():
        rows.append(
            {
                "decade": decade,
                "lemma": lemma,
                "pos": pos_frequency[(decade, lemma)].most_common(1)[0][0],
                "frequency": count,
            }
        )

    return (
        pd.DataFrame(rows)
        .sort_values(["decade", "frequency", "lemma"], ascending=[True, False, True])
        .reset_index(drop=True)
    )
