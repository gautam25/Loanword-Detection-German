# Human benchmark annotations

The actual Human benchmark words are preserved in `data/processed/dldh_master_analysis.xlsx`, sheet `Human Benchmark`. The category-specific source columns are:

| Category | Reported count | Recorded words |
|---|---|---|
| Anglicism | D | E |
| Gallicism | F | G |
| Latinism | H | I |
| Arabic | J | K |

Column L contains the Human benchmark notes. Rows 3–87 contain 68 evaluated sentences and 17 unevaluated fifth-sample rows; the latter have no `Word Count` and are excluded consistently from the reported evaluation.

## Released files

`data/processed/human_benchmark_word_lists.csv` is the source-preserving sentence-level release. It contains all 68 evaluated sentences, the reported category counts, the word-list cells exactly as stored, the Human benchmark notes, and the original workbook row numbers.

`data/processed/human_benchmark_annotation_items.csv` is a normalized transcription for searching and filtering. It has one row per comma- or semicolon-separated lexical item in the source cells and records the source workbook, sheet, and cell. It is an item-level transcription, not a completed token alignment.

`data/processed/human_benchmark_alignment_issues.csv` contains every sentence-category pair where the reported count and number of listed items disagree. Its adjudication fields are deliberately empty. Resolving them requires the authors to inspect each sentence and decide whether the difference represents repeated token occurrences, compounds, spelling or inflection variants, an omitted word, or an incorrect count.

## Preserved totals

| Category | Reported token-occurrence count | Items explicitly listed |
|---|---:|---:|
| Anglicism | 8 | 6 |
| Gallicism | 62 | 54 |
| Latinism | 77 | 71 |
| Arabic | 1 | 1 |

The paper's evaluated total is 147 Anglicism, Gallicism, and Latinism occurrences; Arabic was not included in that total. All positive sentence-category pairs have a nonempty recorded word-list cell.

There are 15 count/word-list disagreements: 2 Anglicism, 5 Gallicism, and 8 Latinism pairs. The repository therefore preserves substantially more than binary sentence labels, but it does not claim that the historical annotation is already a fully adjudicated token-level Human benchmark.

## Reproduction

Run:

```bash
python scripts/build_benchmark.py \
  data/processed/dldh_master_analysis.xlsx \
  --output-dir data/processed
```

The repository validator regenerates and compares all three Human benchmark annotation CSV files with the committed workbook.

## Author-adjudication procedure

For every row in `human_benchmark_alignment_issues.csv`:

1. inspect the sentence and the cited source cells;
2. enter every counted token occurrence in sentence order in `adjudicated_token_occurrences`;
3. explain any correction to the historical count or word list in `adjudication_note`;
4. change `adjudication_status` only after a second check;
5. preserve the original count and raw word list in separate fields.

Until these 15 rows are resolved, the raw word lists and counts remain the historical source of record.
