# Human benchmark annotations

The actual Human benchmark words are preserved in `data/processed/dldh_master_analysis.xlsx`, sheet `Human Benchmark`. The category-specific source columns are:

| Category | Reported count | Recorded words |
|---|---|---|
| Anglicism | D | E |
| Gallicism | F | G |
| Latinism | H | I |
| Arabic | J | K |

Column L contains the Human benchmark notes. Rows 3–86 contain 68 evaluated sentences and 17 unevaluated fifth-sample rows; the latter have no `Word Count` and are excluded consistently from the reported evaluation.

## Released files

`data/processed/human_benchmark_word_lists.csv` is the source-preserving sentence-level release. It contains all 68 evaluated sentences, the reported category counts, the word-list cells exactly as stored, the Human benchmark notes, and the original workbook row numbers.

`data/processed/human_benchmark_annotation_items.csv` is a normalized transcription for searching and filtering. It has one row per comma- or semicolon-separated lexical item in the source cells and records the source workbook, sheet, and cell. It is an item-level transcription, not a completed token alignment.

`data/processed/human_benchmark_alignment_issues.csv` contains every sentence-category pair where the reported count and number of listed items disagree. Its adjudication fields are deliberately empty. Resolving them requires the authors to inspect each sentence and decide whether the difference represents repeated token occurrences, compounds, spelling or inflection variants, an omitted word, or an incorrect count.

## Authoritative totals and sentence-row discrepancy

| Category | Sentence-row subtotal | Authoritative summary | Items explicitly listed |
|---|---:|---:|---:|
| Anglicism | 8 | 8 | 6 |
| Gallicism | 62 | 62 | 54 |
| Latinism | 77 | 78 | 71 |
| Arabic | 1 | 1 | 1 |

The workbook itself contains both totals. The evaluated sentence-row count cells sum to 147 Anglicism, Gallicism, and Latinism occurrences, while the decade summary in `Human Benchmark!D92:G108` records the authoritative 148. Arabic is not included in the comparative total; including its single occurrence gives 149. All positive sentence-category pairs have a nonempty recorded word-list cell.

## 1880 reconciliation

The only difference between the sentence-row subtotals and the authoritative decade summary is in 1880. Sentence-row cells `H13:H16` total five Latinisms, whereas summary cell `F94` records six. Both authors confirmed that the historically annotated component `Bier` is counted once in `Bierpanschprozesse` and once in `Bierexport`. Sentence `1880_01` therefore has these five Latinism component occurrences, in sentence order:

1. `Chemikalien`;
2. `Bier` in `Bierpanschprozesse`;
3. `Prozess` in `Bierpanschprozesse`;
4. `existieren` in historical spelling `existirt`;
5. `Bier` in `Bierexport`.

With `Form` in sentence `1880_02`, the authoritative 1880 Latinism count is six. `human_benchmark_confirmed_corrections.csv` records the reconciliation and all cited source cells. `human_benchmark_authoritative_by_decade.csv` directly exports the authoritative summary, while `human_benchmark_confirmed_totals.csv` compares it with the sentence-row subtotal. The separate Harmonic Mean workbook independently records the same 148 evaluated occurrences.

This correction preserves the historical Human classification of `Bier` as a Latinism for report reproduction. It does not make a new claim that the direct donor language is etymologically certain.

There are 15 count/word-list disagreements: 2 Anglicism, 5 Gallicism, and 8 Latinism pairs. The repository therefore preserves substantially more than binary sentence labels, but it does not claim that the historical annotation is already a fully adjudicated token-level Human benchmark.

## Reproduction

Run:

```bash
python scripts/build_benchmark.py \
  data/processed/dldh_master_analysis.xlsx \
  --output-dir data/processed

python scripts/build_human_benchmark_corrections.py
```

The repository validator regenerates the source-preserving annotation files, extracts the authoritative decade summary, verifies the 1880 reconciliation, and checks that `benchmark_manual_scores.csv` totals 148 while retaining the original sentence-row counts in provenance columns.

## Author-adjudication procedure

For every row in `human_benchmark_alignment_issues.csv`:

1. inspect the sentence and the cited source cells;
2. enter every counted token occurrence in sentence order in `adjudicated_token_occurrences`;
3. explain any correction to the historical count or word list in `adjudication_note`;
4. change `adjudication_status` only after a second check;
5. preserve the original count and raw word list in separate fields.

Until these 15 rows are resolved, the raw word lists and counts remain the historical source of record.
