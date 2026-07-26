#!/usr/bin/env python3
"""Run lightweight repository checks before a release or submission."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "pyproject.toml",
    "requirements.txt",
    "prompts/sentence_level_three_categories.txt",
    "docs/annotation_guidelines.md",
    "notebooks/01_extract_sentences.ipynb",
    "notebooks/02_extract_lemmas.ipynb",
    "notebooks/03_dictionary_lookup.ipynb",
    "notebooks/04_llm_classification.ipynb",
    "notebooks/05_evaluate_benchmark.ipynb",
    "notebooks/06_create_figures.ipynb",
]


def main() -> int:
    problems: list[str] = []
    for relative in REQUIRED:
        if not (ROOT / relative).exists():
            problems.append(f"Missing: {relative}")

    for path in (ROOT / "notebooks").glob("*.ipynb"):
        notebook = json.loads(path.read_text(encoding="utf-8"))
        if notebook.get("nbformat") != 4:
            problems.append(f"Unexpected notebook format: {path.name}")
        if any(cell.get("outputs") for cell in notebook.get("cells", []) if cell.get("cell_type") == "code"):
            problems.append(f"Saved outputs found: {path.name}")
        if not any(cell.get("cell_type") == "markdown" for cell in notebook.get("cells", [])):
            problems.append(f"No Markdown documentation: {path.name}")

    if problems:
        print("Repository validation failed:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("Repository validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
