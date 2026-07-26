"""Exact surface-form lookup against the German Kaikki dictionary dump."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import gzip
import hashlib
import json
import re
from typing import Iterable

import pandas as pd
import requests
from tqdm.auto import tqdm

KAIKKI_URL = "https://kaikki.org/dictionary/German/kaikki.org-dictionary-German.jsonl.gz"
TOKEN_RE = re.compile(r"[^A-Za-zÀ-ÖØ-öø-ÿÄÖÜäöüß]")

DIRECT_PATTERNS = {
    "anglicism": (
        "borrowed from english",
        "loanword from english",
        "entlehnt aus dem englischen",
        "englisches lehnwort",
        "unadapted borrowing from english",
    ),
    "gallicism": (
        "borrowed from french",
        "loanword from french",
        "entlehnt aus dem französischen",
        "französisches lehnwort",
    ),
    "latinism": (
        "borrowed from latin",
        "loanword from latin",
        "entlehnt aus dem lateinischen",
        "lateinisches lehnwort",
    ),
    "arabic": (
        "borrowed from arabic",
        "loanword from arabic",
        "entlehnt aus dem arabischen",
        "arabisches lehnwort",
    ),
}

WEAK_MARKERS = (
    "semantic loan",
    "ultimately from",
    "probably via",
    "cognate with",
    "compare also",
    "influenced by",
)


def normalize_token(value: object) -> str:
    """Normalize a surface token without lemmatizing it."""

    return TOKEN_RE.sub("", str(value)).casefold()


def sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_kaikki(
    destination: str | Path,
    url: str = KAIKKI_URL,
    timeout: int = 180,
    force: bool = False,
) -> Path:
    """Download and cache the compressed German Kaikki dump."""

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and not force:
        return destination

    with requests.get(url, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        with destination.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)
    return destination


def classify_etymology(etymology_text: str) -> set[str]:
    """Return direct donor-language categories found in etymology text."""

    text = str(etymology_text or "").casefold()
    if not text or any(marker in text for marker in WEAK_MARKERS):
        return set()
    return {
        category
        for category, patterns in DIRECT_PATTERNS.items()
        if any(pattern in text for pattern in patterns)
    }


def scan_kaikki(
    dictionary_path: str | Path,
    needed_words: Iterable[str],
) -> pd.DataFrame:
    """Scan the dump once and retain auditable matched etymology entries."""

    needed = {normalize_token(word) for word in needed_words if normalize_token(word)}
    records: list[dict[str, object]] = []

    with gzip.open(dictionary_path, "rt", encoding="utf-8") as handle:
        for line in tqdm(handle, desc="Scanning Kaikki"):
            entry = json.loads(line)
            word = normalize_token(entry.get("word", ""))
            if word not in needed:
                continue
            etymology = str(entry.get("etymology_text") or "").strip()
            categories = classify_etymology(etymology)
            if not categories:
                continue
            records.append(
                {
                    "word": word,
                    "categories": ";".join(sorted(categories)),
                    "etymology_text": etymology,
                    "source": "Kaikki German Wiktionary dump",
                }
            )

    if not records:
        return pd.DataFrame(columns=["word", "categories", "etymology_text", "source"])

    result = pd.DataFrame(records)
    return result.drop_duplicates().sort_values(["word", "categories"]).reset_index(drop=True)


def build_word_map(audit: pd.DataFrame) -> dict[str, set[str]]:
    """Convert the audit table to a word-to-categories mapping."""

    mapping: defaultdict[str, set[str]] = defaultdict(set)
    for row in audit.itertuples(index=False):
        mapping[row.word].update(str(row.categories).split(";"))
    return dict(mapping)


def classify_sentences(
    sentences: pd.DataFrame,
    word_map: dict[str, set[str]],
    sentence_column: str = "sentence",
) -> pd.DataFrame:
    """Classify token occurrences in every sentence using exact lookup."""

    if sentence_column not in sentences.columns:
        raise ValueError(f"Column '{sentence_column}' was not found.")

    output_rows: list[dict[str, object]] = []
    categories = ("anglicism", "gallicism", "latinism", "arabic")

    for row in sentences.to_dict(orient="records"):
        found: dict[str, list[str]] = {category: [] for category in categories}
        for raw_token in str(row[sentence_column]).split():
            token = normalize_token(raw_token)
            for category in word_map.get(token, set()):
                found[category].append(token)

        result = dict(row)
        for category in categories:
            result[f"{category}_count"] = len(found[category])
            result[f"{category}s"] = "; ".join(found[category])
        output_rows.append(result)

    return pd.DataFrame(output_rows)
