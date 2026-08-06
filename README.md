# LLM-Based Loanword Detection in German Parliamentary Debates, 1860-2020

Reproducibility repository for the final report by Gautam Sinha and Angelina Trümper. The study compares GPT-5.5 sentence batches, GPT-5.5 single-sentence classification, GPT-5.4-mini single-sentence classification, exact Kaikki lookup, and lemma-frequency language-model classification.

Repository: https://github.com/gautam25/Loanword-Detection-German

## Reproducible evidence

- 17 decades, 12,444 spelling-corrected sentences, and 369,467 stored tokens;
- 20,089 recorded lemma-POS keys (20,088 nonblank) and the complete 17-sheet classification workbook;
- 68 benchmark sentences with 147 evaluated English/French/Latin occurrences;
- corrected benchmark metrics regenerated from the master workbook;
- Figure 4 regenerated from the master and lemma-frequency workbooks;
- pinned corpus URLs, per-file SHA-256 checks, dependency lock, tests, and CI.

The source audit identified 208 blank/misaligned lemma-classification rows and 343 lemma-POS units with inconsistent classes across decades. The raw workbook is unchanged, all affected rows are listed in `data/processed/lemma_classification_issues.csv`, and both historical and aligned-only trend series are provided. See [docs/reproducibility.md](docs/reproducibility.md).

## Install and validate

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

python scripts/extract_trends.py \
  data/processed/dldh_master_analysis.xlsx \
  --output results/normalized_trends.csv

python scripts/build_source_outputs.py
```

The last command regenerates `lemma_frequency_trends.csv`, `lemma_classification_issues.csv`, and the 102-row Figure 4 table.

## Pipeline

Run the numbered notebooks in order:

1. `01_extract_sentences.ipynb` downloads checksum-verified corpus files and reproduces length-stratified sampling.
2. `02_extract_lemmas.ipynb` uses the corrected-sentence workbook and preserves lemma-POS units.
3. `03_dictionary_lookup.ipynb` runs immediate-donor exact Kaikki lookup on corrected sentences.
4. `04_llm_classification.ipynb` runs/resumes the sentence-level API condition with raw responses and statuses.
5. `05_evaluate_benchmark.ipynb` recalculates detection and strict-category metrics.
6. `06_create_figures.ipynb` creates the benchmark and report Figure 4 outputs.

New lemma runs pin `de_core_news_lg` 3.8.0 and print spaCy/model metadata. The historical model version was not recorded.

## Methodological rules

- Classify the immediate donor language into German, not the deepest etymological origin.
- Count token occurrences, including repetitions.
- Treat compounds as one token when a lexical component is a borrowing.
- Exclude names, institutions, parties, trademarks, abbreviations, and document numbers unless independently established as lexical borrowings.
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
paper/              legacy course template; final paper source still requested
```

## Benchmark summary

| Method | Detection F1 | Strict-category F1 |
|---|---:|---:|
| GPT-5.5, 50-sentence historical run | 0.760 | 0.636 |
| Exact dictionary lookup | 0.182 | 0.182 |
| GPT-5.4-mini, one sentence | 0.316 | 0.186 |
| GPT-5.5, one-sentence historical run | 0.841 | 0.780 |

These values use the fixed 147-occurrence denominator and distinguish detection from exact donor-category classification. They document rather than overwrite the report's historical harmonic-mean table.

## Authors

Gautam Sinha and Angelina Trümper.
