"""Reliable sentence-level LLM classification with checkpoints and validation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import json
import random
import re
import time
from typing import Any

import pandas as pd

EXPECTED_LIST_FIELDS = {
    "Anglicisms": "word count Anglicism",
    "Gallicisms": "word count Gallicism",
    "Latinisms": "word count Latinism",
    "Arabic": "word count Arabic",
    "uncertain cases": None,
}


@dataclass(frozen=True)
class LLMConfig:
    model: str
    base_url: str
    prompt_version: str
    reasoning_effort: str = "none"
    temperature: float = 0.0
    max_output_tokens: int = 500
    max_retries: int = 4
    request_delay_seconds: float = 0.5


def clean_json_text(text: str) -> str:
    """Remove markdown fences and retain the outermost JSON object."""

    text = str(text).strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    return text[start : end + 1].strip() if start >= 0 and end >= start else text


def validate_payload(payload: dict[str, Any], include_arabic: bool) -> list[str]:
    """Return schema problems rather than silently deleting bad fields."""

    errors: list[str] = []
    required_lists = ["Anglicisms", "Gallicisms", "Latinisms", "uncertain cases"]
    if include_arabic:
        required_lists.append("Arabic")

    for field in required_lists:
        if field not in payload:
            errors.append(f"missing field: {field}")
        elif not isinstance(payload[field], list):
            errors.append(f"field is not a list: {field}")

    for list_field, count_field in EXPECTED_LIST_FIELDS.items():
        if list_field == "Arabic" and not include_arabic:
            continue
        if count_field is None:
            continue
        if count_field not in payload:
            errors.append(f"missing field: {count_field}")
            continue
        try:
            count = int(payload[count_field])
        except (TypeError, ValueError):
            errors.append(f"count is not an integer: {count_field}")
            continue
        if isinstance(payload.get(list_field), list) and count != len(payload[list_field]):
            errors.append(f"count/list mismatch: {count_field} vs {list_field}")
    return errors


def analyze_sentence(
    client,
    sentence: str,
    prompt: str,
    config: LLMConfig,
    include_arabic: bool = False,
) -> dict[str, Any]:
    """Call the model with retries and preserve the raw response."""

    last_error = ""
    for attempt in range(1, config.max_retries + 1):
        try:
            response = client.responses.create(
                model=config.model,
                instructions=prompt,
                input=str(sentence),
                reasoning={"effort": config.reasoning_effort},
                temperature=config.temperature,
                max_output_tokens=config.max_output_tokens,
            )
            raw = response.output_text
            payload = json.loads(clean_json_text(raw))
            validation_errors = validate_payload(payload, include_arabic=include_arabic)
            return {
                "status": "ok" if not validation_errors else "schema_error",
                "error_message": "; ".join(validation_errors),
                "raw_response": raw,
                "payload": payload,
                "attempts": attempt,
            }
        except Exception as exc:  # API and JSON errors are retained, not converted to zeros.
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < config.max_retries:
                wait = min(30.0, (2 ** (attempt - 1)) + random.random())
                time.sleep(wait)

    return {
        "status": "api_error",
        "error_message": last_error,
        "raw_response": "",
        "payload": {},
        "attempts": config.max_retries,
    }


def run_classification(
    frame: pd.DataFrame,
    client,
    prompt: str,
    config: LLMConfig,
    output_path: str | Path,
    text_column: str = "sentence",
    id_column: str = "sentence_id",
    include_column: str | None = "include_in_benchmark",
    include_arabic: bool = False,
    checkpoint_every: int = 10,
) -> pd.DataFrame:
    """Run or resume an experiment and checkpoint successful and failed rows."""

    required = {text_column, id_column}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    selected = frame.copy()
    if include_column and include_column in selected.columns:
        selected = selected[selected[include_column].astype(bool)].copy()

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    completed: dict[str, dict[str, Any]] = {}
    if output_path.exists():
        existing = pd.read_csv(output_path)
        completed = {
            str(row[id_column]): row
            for row in existing.to_dict(orient="records")
            if str(row.get("status", "")) in {"ok", "schema_error"}
        }

    rows: list[dict[str, Any]] = []
    timestamp = datetime.now(timezone.utc).isoformat()

    for index, source_row in enumerate(selected.to_dict(orient="records"), start=1):
        sentence_id = str(source_row[id_column])
        if sentence_id in completed:
            rows.append(completed[sentence_id])
            continue

        result = analyze_sentence(
            client,
            sentence=str(source_row[text_column]),
            prompt=prompt,
            config=config,
            include_arabic=include_arabic,
        )
        payload = result.pop("payload")
        row = dict(source_row)
        row.update(payload)
        row.update(result)
        row.update(
            {
                "model": config.model,
                "base_url": config.base_url,
                "prompt_version": config.prompt_version,
                "temperature": config.temperature,
                "reasoning_effort": config.reasoning_effort,
                "run_timestamp_utc": timestamp,
            }
        )
        rows.append(row)

        if index % checkpoint_every == 0:
            pd.DataFrame(rows).to_csv(output_path, index=False, encoding="utf-8-sig")
        time.sleep(config.request_delay_seconds)

    result_frame = pd.DataFrame(rows)
    result_frame.to_csv(output_path, index=False, encoding="utf-8-sig")
    return result_frame
