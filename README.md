# Historical Loanword Detection in German Political Debates

This repository contains the reproducible code, prompts, processed benchmark data, and paper template for a diachronic study of Anglicisms, Gallicisms, Latinisms, and Arabic borrowings in German political debates from 1860 to 2020.

The central methodological question is whether historical loanword trends remain stable across detection methods. The project compares an exact Kaikki dictionary baseline with sentence-level language-model classifications and a manually checked benchmark.

## Research questions

1. How did the frequency of the four borrowing categories change between 1860 and 2020?
2. How accurately do exact dictionary lookup and language-model methods identify loanwords compared with human annotation?
3. How do model choice and prompt context affect recall, false positives, category errors, and the resulting historical trends?

## Important methodological decisions

- Words are classified by the **immediate donor language into German**, not by their ultimate historical origin.
- Frequencies count **token occurrences**, including repeated occurrences.
- Proper names, institutions, companies, abbreviations, and distant etymological ancestors are excluded.
- The quantitative benchmark uses 68 fully annotated sentences: four sentences from each of 17 decades.
- The comparative benchmark evaluates English, French, and Latin. Arabic is retained in the historical descriptive analysis but excluded from category-level model comparison because the benchmark contains only one Arabic-origin occurrence and not every model condition produced Arabic predictions.
- Detection and strict donor-category classification are evaluated separately.

## Repository structure

```text
.
├── data/
│   ├── README.md
│   ├── raw/                     # regenerated; large files are ignored
│   └── processed/
│       ├── dldh_master_analysis.xlsx
│       ├── benchmark_manual_scores.csv
│       ├── benchmark_metrics.csv
│       └── normalized_trends.csv
├── docs/
│   ├── annotation_guidelines.md
│   ├── experiment_registry.md
│   └── ai_use_log.md
├── figures/
├── notebooks/
│   ├── 01_extract_sentences.ipynb
│   ├── 02_extract_lemmas.ipynb
│   ├── 03_dictionary_lookup.ipynb
│   ├── 04_llm_classification.ipynb
│   ├── 05_evaluate_benchmark.ipynb
│   └── 06_create_figures.ipynb
├── paper/                       # ACL/Overleaf template
├── prompts/
├── results/
├── scripts/
├── src/loanword_detection/
└── tests/
```

## Main coding improvements

The cleaned pipeline fixes the following problems in the original Colab notebooks:

- HTTP downloads fail loudly instead of continuing with missing files.
- Sentence IDs, fixed random seeds, and sample summaries are stored.
- Small length groups can be retained explicitly; the 1940 shortage is no longer hidden.
- The lemma test-decade filter is actually applied.
- spaCy processing uses `nlp.pipe` rather than one sentence at a time.
- Arabic counts use token occurrences, just like the other categories.
- Kaikki classification applies the same immediate-donor rule to all four categories.
- Matched etymology text and the dictionary file hash are saved for auditing.
- LLM failures remain `api_error` or `schema_error`; they are never changed to zero predictions.
- LLM runs save raw responses, retry counts, checkpoints, model metadata, and prompt versions.
- The evaluation fixes the gold denominator at 147 English/French/Latin occurrences.
- Detection and strict-category precision, recall, and F1 are reported separately.
- Unknown class labels and invalid numeric values raise errors rather than silently becoming valid data.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
python scripts/validate_repository.py
```

Build the benchmark and metrics from the workbook:

```bash
python scripts/build_benchmark.py \
  data/processed/dldh_master_analysis.xlsx \
  --output-dir results
```

Extract the normalized trend tables:

```bash
python scripts/extract_trends.py \
  data/processed/dldh_master_analysis.xlsx \
  --output results/normalized_trends.csv
```

## Run in Google Colab

In a new Colab notebook, clone the repository and install it:

```python
!git clone https://github.com/USERNAME/REPOSITORY.git
%cd REPOSITORY
!pip install -q -e ".[dev]"
```

Then open the numbered notebooks in order. Replace `USERNAME/REPOSITORY` after the GitHub repository has been created.

For the LLM notebook, enter the API key interactively or use Colab Secrets. Do not place a key in a notebook, output cell, `.env` file committed to Git, or screenshot.

## Reproducible notebook order

1. `01_extract_sentences.ipynb` downloads and samples sentences.
2. `02_extract_lemmas.ipynb` creates decade-level lemma frequencies.
3. `03_dictionary_lookup.ipynb` creates the exact Kaikki baseline and audit table.
4. `04_llm_classification.ipynb` runs or resumes sentence-level API calls.
5. `05_evaluate_benchmark.ipynb` calculates fixed-denominator metrics.
6. `06_create_figures.ipynb` creates paper figures and a LaTeX table.

## Current benchmark summary

The supplied workbook contains 147 annotated English/French/Latin loanword occurrences across the 68 evaluated sentences. Recalculation from the manual scoring columns produces the following preliminary F1 scores:

| Method | Detection F1 | Strict-category F1 |
|---|---:|---:|
| Historical stronger model, 50-sentence prompt | 0.760 | 0.636 |
| Exact dictionary lookup | 0.182 | 0.182 |
| `openai/gpt-5.4-mini`, one sentence | 0.316 | 0.186 |
| Historical stronger model, one sentence | 0.841 | 0.780 |

These values are preliminary because the exact identifiers of the two historical stronger-model conditions still need to be recorded. See `docs/experiment_registry.md`.

## Data and external resources

See `data/README.md` for corpus and dictionary links, regeneration details, and file-size policy. Large corpus and dictionary files are intentionally excluded from Git.

## Before final publication

- Add the exact identifiers and execution dates for both historical stronger-model conditions.
- Pin the source corpus to a commit hash.
- Record the Kaikki retrieval date and hash.
- Add a token-level adjudicated gold file; the current evaluation relies on manual sentence-level outcome counts.
- Double-annotate a subset and calculate agreement before adjudication.
- Run every notebook from a clean Colab runtime.
- Update `docs/ai_use_log.md` with genuine before/after examples.
- Replace the placeholder GitHub URL in the paper and README.

## Authors

Gautam Sinha and Angelina Trümper.
