"""spaCy-based lemma extraction from decade-level sentence sheets."""

from __future__ import annotations

from collections import Counter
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
        normalized = {str(col).strip().casefold(): col for col in frame.columns}
        sentence_col = normalized.get("sentence")
        if sentence_col is None:
            raise ValueError(f"Sheet {sheet!r} has no 'sentence' column.")
        selected_columns = [sentence_col]
        rename = {sentence_col: "sentence"}
        for candidates, target in (
            (("word_count", "word count"), "word_count"),
            (("group", "category"), "group"),
        ):
            source = next((normalized[name] for name in candidates if name in normalized), None)
            if source is not None:
                selected_columns.append(source)
                rename[source] = target
        selected = frame[selected_columns].rename(columns=rename)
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
    frequency: Counter[tuple[int, str, str]] = Counter()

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
            key = (int(decade), lemma, token.pos_)
            frequency[key] += 1

    rows: list[dict[str, object]] = []
    for (decade, lemma, pos), count in frequency.items():
        rows.append(
            {
                "decade": decade,
                "lemma": lemma,
                "pos": pos,
                "frequency": count,
            }
        )

    return (
        pd.DataFrame(rows)
        .sort_values(
            ["decade", "frequency", "lemma", "pos"],
            ascending=[True, False, True, True],
        )
        .reset_index(drop=True)
    )
