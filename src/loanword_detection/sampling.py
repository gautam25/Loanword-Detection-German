"""Sentence extraction and balanced sampling for the DeuParl corpus."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable

import pandas as pd
import requests

DEFAULT_URL_TEMPLATE = (
    "https://raw.githubusercontent.com/cyr19/syntaxchange/main/"
    "data/deuparl_final/parsed_v4_balanced_450_3/biaffine_lstm/{year}.conllu"
)
WORD_PATTERN = re.compile(r"[A-Za-zÄÖÜäöüß0-9]+")


@dataclass(frozen=True)
class SamplingConfig:
    """Configuration for one decade-level sample."""

    year: int
    per_group: int = 250
    random_state: int = 42
    shortage_policy: str = "all_available"


def download_conllu(
    year: int,
    output_dir: str | Path,
    url_template: str = DEFAULT_URL_TEMPLATE,
    timeout: int = 120,
) -> Path:
    """Download one CoNLL-U file and fail loudly on HTTP errors."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{year}.conllu"
    url = url_template.format(year=year)

    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    output_path.write_bytes(response.content)
    return output_path


def extract_sentences(conllu_path: str | Path) -> list[str]:
    """Extract ``# text =`` sentence lines from a CoNLL-U file."""

    sentences: list[str] = []
    with Path(conllu_path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("# text = "):
                sentences.append(line.removeprefix("# text = ").strip())
    return sentences


def count_words(sentence: str) -> int:
    """Count alphanumeric German word tokens consistently."""

    return len(WORD_PATTERN.findall(str(sentence)))


def length_group(word_count: int) -> str:
    """Map a sentence length to the project sampling strata."""

    if word_count <= 15:
        return "short"
    if word_count <= 40:
        return "medium"
    return "long"


def build_sentence_table(sentences: Iterable[str], year: int) -> pd.DataFrame:
    """Create a sentence table with stable IDs and length groups."""

    frame = pd.DataFrame({"sentence": list(sentences)})
    frame.insert(0, "year", int(year))
    frame.insert(
        1,
        "sentence_id",
        [f"{year}_{index:05d}" for index in range(1, len(frame) + 1)],
    )
    frame["word_count"] = frame["sentence"].map(count_words)
    frame["group"] = frame["word_count"].map(length_group)
    return frame


def balanced_sample(
    frame: pd.DataFrame,
    per_group: int = 250,
    random_state: int = 42,
    shortage_policy: str = "all_available",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sample equally from short, medium, and long sentences.

    ``shortage_policy='all_available'`` retains all available items when a
    group contains fewer than ``per_group`` sentences. ``'raise'`` fails.
    """

    required = {"sentence", "word_count", "group"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if shortage_policy not in {"all_available", "raise"}:
        raise ValueError("shortage_policy must be 'all_available' or 'raise'")

    samples: list[pd.DataFrame] = []
    summary_rows: list[dict[str, object]] = []

    for group in ("short", "medium", "long"):
        subset = frame.loc[frame["group"] == group].copy()
        available = len(subset)
        if available < per_group and shortage_policy == "raise":
            raise ValueError(
                f"Group '{group}' contains {available} sentences; "
                f"{per_group} are required."
            )
        selected = min(per_group, available)
        sampled = subset.sample(n=selected, random_state=random_state)
        samples.append(sampled)
        summary_rows.append(
            {
                "group": group,
                "available_sentences": available,
                "selected_sentences": selected,
                "mean_word_count": subset["word_count"].mean(),
                "median_word_count": subset["word_count"].median(),
            }
        )

    combined = pd.concat(samples, ignore_index=True)
    combined = combined.sample(frac=1, random_state=random_state).reset_index(drop=True)
    combined["sample_order"] = range(1, len(combined) + 1)

    summary = pd.DataFrame(summary_rows)
    summary.insert(0, "year", frame["year"].iloc[0] if "year" in frame else pd.NA)
    summary["overall_available"] = len(frame)
    summary["overall_selected"] = len(combined)
    summary["overall_mean_word_count"] = frame["word_count"].mean()
    summary["overall_median_word_count"] = frame["word_count"].median()
    return combined, summary


def process_decade(
    config: SamplingConfig,
    raw_dir: str | Path,
    output_dir: str | Path,
    url_template: str = DEFAULT_URL_TEMPLATE,
) -> tuple[Path, Path]:
    """Download, extract, sample, and save one decade."""

    raw_path = download_conllu(config.year, raw_dir, url_template=url_template)
    frame = build_sentence_table(extract_sentences(raw_path), config.year)
    sample, summary = balanced_sample(
        frame,
        per_group=config.per_group,
        random_state=config.random_state,
        shortage_policy=config.shortage_policy,
    )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    sample_path = output_dir / f"sampled_sentences_{config.year}.csv"
    summary_path = output_dir / f"sampling_summary_{config.year}.csv"
    sample.to_csv(sample_path, index=False, encoding="utf-8-sig")
    summary.to_csv(summary_path, index=False, encoding="utf-8-sig")
    return sample_path, summary_path
