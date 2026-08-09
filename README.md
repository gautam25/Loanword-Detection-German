# LLM-Based Loanword Detection in German Parliamentary Debates, 1860–2020

Reproducibility repository for the submitted paper by Gautam Sinha and Angelina Trümper. The study compares GPT-5.5 Classification with Large Batches, GPT-5.5 Classification with Small Batches, GPT-5.4 mini Classification with Small Batches, the Lemma-frequency language-model pipeline, and the Kaikki dictionary pipeline. These names follow the paper exactly; stable identifiers used in code and CSV files are mapped in [docs/terminology.md](docs/terminology.md).

Repository: https://github.com/gautam25/Loanword-Detection-German

## Reproducible evidence

- 17 decades, 12,444 spelling-corrected sentences, and 369,467 stored tokens;
- 121,609 content-word occurrences, 19,801 distinct lemma strings, and 20,089 distinct lemma–POS units reported in the paper;
- a Human benchmark containing 68 sentences, 2,050 tokens, and 147 evaluated Anglicism, Gallicism, or Latinism occurrences;
- the Human benchmark's actual category-specific word lists, with sentence-, item-, and workbook-cell provenance exports;
- the five reported Harmonic Mean values extracted directly from the submitted paper source;
- the relative-change comparison regenerated from the master and Lemma-frequency language-model pipeline workbooks;
- the submitted LaTeX source and figure assets;
- the exact historical prompts supplied for GPT-5.5 Classification with Large Batches and the Lemma-frequency language-model pipeline;
- pinned corpus URLs, per-file SHA-256 checks, dependency lock, tests, and CI.

The source audit identified 208 blank or misaligned lemma-classification rows and 343 lemma–POS units with inconsistent classes across decades. The source workbook is unchanged, all affected rows are listed in `data/processed/lemma_classification_issues.csv`, and both the paper-reproduction series and an aligned-only sensitivity series are provided. See [docs/reproducibility.md](docs/reproducibility.md).

The Human benchmark word lists are preserved in the master workbook and exported in `data/processed/human_benchmark_word_lists.csv` and `data/processed/human_benchmark_annotation_items.csv`. Fifteen count/word-list disagreements are isolated in `data/processed/human_benchmark_alignment_issues.csv` for author adjudication; no missing token occurrence is inferred. See [docs/human_benchmark.md](docs/human_benchmark.md).

## Install and validate

Windows PowerShell:

```powershell
git clone https://github.com/gautam25/Loanword-Detection-German.git
Set-Location Loanword-Detection-German
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
python -m pytest -q
python scripts\validate_repository.py
```

Linux or macOS:

```bash
git clone https://github.com/gautam25/Loanword-Detection-German.git
cd Loanword-Detection-German
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
pytest -q
python scripts/validate_repository.py
```

The normal validator passes with clearly printed historical/data-quality warnings. `--strict-provenance` converts those warnings into archival failures.

## Regenerate committed tables

```bash
python scripts/build_benchmark.py \
  data/processed/dldh_master_analysis.xlsx \
  --output-dir results

python scripts/extract_paper_results.py

python scripts/extract_trends.py \
  data/processed/dldh_master_analysis.xlsx \
  --output results/normalized_trends.csv

python scripts/build_source_outputs.py
```

`build_benchmark.py` also regenerates the source-preserving Human benchmark word-list, annotation-item, and alignment-issue CSV files. `extract_paper_results.py` extracts the five reported Harmonic Mean values from `paper/submitted/experiments.tex`. The last command regenerates `lemma_frequency_trends.csv`, `lemma_classification_issues.csv`, and the 102-row relative-change table.

## Pipeline

Run the numbered notebooks in order:

1. `01_extract_sentences.ipynb` downloads checksum-verified corpus files and reproduces length-stratified sampling.
2. `02_extract_lemmas.ipynb` implements the preprocessing stage of the Lemma-frequency language-model pipeline and preserves lemma–POS units.
3. `03_dictionary_lookup.ipynb` implements the Kaikki dictionary pipeline on spelling-corrected sentences.
4. `04_llm_classification.ipynb` runs or resumes GPT-5.4 mini Classification with Small Batches and retains raw responses and processing statuses.
5. `05_evaluate_benchmark.ipynb` extracts the 68 sentences used for comparison with the Human benchmark and records exact matches, category errors, missing items, and false positives. It keeps post-submission accounting checks separate from the paper's reported Harmonic Mean table.
6. `06_create_figures.ipynb` creates the benchmark and relative-change outputs with the paper's method labels.

New lemma runs pin `de_core_news_lg` 3.8.0 and print spaCy/model metadata. The historical model version was not recorded.

## Methodological rules

- Define a loanword as an established lexical item that entered German from another language.
- Classify the immediate donor language rather than the deepest etymological origin.
- Count token occurrences, including repetitions.
- Treat compounds as single lexical units and count them when they contain a clearly borrowed component.
- Exclude personal names, place names, organizations, institutions, political parties, companies, trademarks, abbreviations, and document numbers unless the form also functions independently as an established lexical borrowing.
- Keep uncertain cases separate and do not count them as positives.
- Never convert API/schema failures into zero predictions.

## Repository structure

```text
data/source/        immutable author-supplied input workbooks
data/processed/     master workbook and regenerated release tables
data/source_manifest.json
docs/               annotation, experiment, AI-use, and provenance notes
notebooks/          numbered local/Colab workflow
prompts/            versioned model instructions
scripts/            regeneration and validation entry points
src/                tested Python package
tests/              unit and report-consistency tests
paper/submitted/    submitted LaTeX source and figure assets
```

## Reported Model Comparison

| Method | Harmonic Mean |
|---|---:|
| GPT-5.5 Classification with Small Batches | 79.47% |
| Lemma-frequency language-model pipeline | 71.31% |
| GPT-5.5 Classification with Large Batches | 69.00% |
| GPT-5.4 mini Classification with Small Batches | 18.10% |
| Kaikki dictionary pipeline | 17% |

These values and terms reproduce the Harmonic Mean table in the submitted paper. `data/processed/reported_harmonic_mean.csv` is extracted directly from the table in `paper/submitted/experiments.tex`. Additional accounting diagnostics remain available in `data/processed/benchmark_metrics.csv`, but they are explicitly post-submission checks and are not substituted for the paper's reported results.

## Paper source

The supplied LaTeX source is preserved in `paper/submitted/`. Its archive checksum and build instructions are in [paper/submitted/README.md](paper/submitted/README.md).

## Authors

Gautam Sinha and Angelina Trümper.
