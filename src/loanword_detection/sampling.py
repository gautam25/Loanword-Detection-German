"""Sentence extraction and balanced sampling for the DeuParl corpus."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import hashlib
import re
from typing import Iterable

import pandas as pd
import requests

SYNTAXCHANGE_COMMIT = "bed1b960bd714fec5d6a727426791a38ff50b5ea"
DEFAULT_URL_TEMPLATE = (
    f"https://raw.githubusercontent.com/cyr19/syntaxchange/{SYNTAXCHANGE_COMMIT}/"
    "data/deuparl_final/parsed_v4_balanced_450_3/biaffine_lstm/{year}.conllu"
)
EXPECTED_SHA256 = {
    1860: "1effe94ddcdfbd4d5a8a084b4c43732704a19b74fc4c4b201858e194f0dbabea",
    1870: "4549f56ab876ff2e22f0cf17aa434d1efd4d8bab5e380d6f7b1f5285755dcc72",
    1880: "0bfcebf022b5261412afcb3a278c29dee1ed4e36f32789f4c60fbe8c4da76ace",
    1890: "8caded48bc326b2b03d66559cdd93b0a6e3aff486f1190a2c176033e18128722",
    1900: "4d1d2d63a19268b553e04dbe503075937c3a422be64298f004b16fa0aa60457a",
    1910: "4c0ed3647a01352a7c1bbc664d45b4343ee0107244d4aaeb7ca3083ad68ae002",
    1920: "8ea6bb97b7435742eb76c30868faa1a635e8f3f4adbd12470e88781a1cca716d",
    1930: "94391bdcc1d58cfe0312de958e6709a48fa2d5bb7fb0d9c89b2394936ed3c837",
    1940: "cbe595687c7d9c3554bdacb8e9729b9cbc261ca718bc6e35cfe0f3d2247e8ec2",
    1950: "a0a0e8bb10c1b7e9130b4809c1f6f2731223550dbfba2dfab220a9a0d99563aa",
    1960: "f946ed81de3543b2fb4d43a8ca8c422feb72301423c5c290d3d27ec0220ce103",
    1970: "19d335f3eb069d5f69e635ac638e0a3a6a1a0037fbefe48b2af16b0d2740204e",
    1980: "8d455a4a4de223f2b32f8e21475bf29447415763627ca6f3ab70db54f7ea8a90",
    1990: "5cd63771c8b56d5780ecaaf8f9f8503c3c75394b0105444d7502b8e13b9a6273",
    2000: "b1a32e28059e55ece4564f5ececa8ec9b06919aa3eedcbdfbb66efbd96710421",
    2010: "d3d9acbc6c15af3a060eb72ff2422e1f1a3671101146c05951daf8bfe4eaa258",
    2020: "9b03b71f86f7de9309e571cfb77ab793220108c029226fdc5eb289dc703635a4",
}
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
    verify_checksum: bool = True,
) -> Path:
    """Download one CoNLL-U file and fail loudly on HTTP errors."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{year}.conllu"
    url = url_template.format(year=year)

    if output_path.exists():
        if verify_checksum and year in EXPECTED_SHA256:
            actual = hashlib.sha256(output_path.read_bytes()).hexdigest()
            if actual != EXPECTED_SHA256[year]:
                raise ValueError(f"Checksum mismatch for cached {output_path.name}: {actual}")
        return output_path

    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    output_path.write_bytes(response.content)
    if verify_checksum and year in EXPECTED_SHA256:
        actual = hashlib.sha256(response.content).hexdigest()
        if actual != EXPECTED_SHA256[year]:
            output_path.unlink(missing_ok=True)
            raise ValueError(f"Checksum mismatch for downloaded {year}.conllu: {actual}")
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
