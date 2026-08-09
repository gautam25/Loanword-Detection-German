# Parsed GPT prediction words

The master workbook preserves the parsed prediction counts and word lists for the three GPT methods evaluated against the Human benchmark. These values are now exported separately from the Human benchmark annotations so model output cannot be mistaken for Human benchmark data.

## Released files

`data/processed/benchmark_gpt_prediction_lists.csv` contains one row per evaluated sentence and GPT method: 68 sentences × 3 methods = 204 rows. Each row preserves the method input sentence, category counts, original word-list cells, uncertain cases where available, and workbook-cell provenance.

`data/processed/benchmark_gpt_prediction_items.csv` is a normalized transcription with one row per stored classified or uncertain item. It contains 304 classified prediction items and 14 uncertain items.

These files contain parsed predictions retained in the workbook. They are not raw model response logs and do not reconstruct missing model identifiers, request identifiers, execution dates, or response metadata.

## Method totals

| Method | Classified items | Uncertain items |
|---|---:|---:|
| GPT-5.5 Classification with Large Batches | 96 | not preserved in the workbook |
| GPT-5.4 mini Classification with Small Batches | 68 | 14 |
| GPT-5.5 Classification with Small Batches | 140 | not preserved in the workbook |

For all 304 classified prediction items, the stored Anglicism, Gallicism, and Latinism counts equal the number of items in the corresponding word-list cells. Zero-prediction cells retain the workbook's em dash where it was stored.

The large-batch workbook block also contains Arabic-header columns `S:T`, but the cells are blank for all 68 evaluated sentences. They are not converted into zero predictions. The submitted-paper comparison and the exact historical large-batch prompt classify Anglicisms, Gallicisms, and Latinisms; the prediction exports follow that scope.

## Workbook provenance

| Method | Input sentence | Counts and word lists | Uncertain cases |
|---|---|---|---|
| GPT-5.5 Classification with Large Batches | column B | M:R | not preserved in the method block |
| GPT-5.4 mini Classification with Small Batches | AR | AT:AY | AZ |
| GPT-5.5 Classification with Small Batches | BJ | BK:BP | not preserved in the method block |

The output rows retain the original workbook row and cell addresses. No predicted word was etymologically reclassified, spelling-corrected, or inferred during export. Comma- and semicolon-separated source cells are split only to construct the item-level transcription; the complete original cell remains in `raw_word_list`.

## Reproduction

Run:

```bash
python scripts/build_benchmark.py \
  data/processed/dldh_master_analysis.xlsx \
  --output-dir data/processed
```

The repository validator regenerates both files from the committed workbook, checks their row totals, and verifies that every stored GPT category count agrees with its word-list length.
