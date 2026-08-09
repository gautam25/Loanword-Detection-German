# Data

## Immutable author-supplied sources

- `source/spelling_corrected_modernized_sentences.xlsx`: 12,444 corrected sentences on 17 decade sheets; exact row-order export of the master's corrected-sentence columns after Excel quote normalization.
- `source/lemma_frequency_data.xlsx`: the source workbook for the Lemma-frequency language-model pipeline, containing 50,489 decade-specific rows with class, source, and uncertainty reason. The paper reports 20,089 distinct lemma–POS units; the audit shows that this includes one blank unit, leaving 20,088 nonblank units.
- `source/harmonic_mean_calculations.xlsx`: the original historical workbook containing the five methods' decade-level exact match, missing, false positive, and category error counts and the Harmonic Mean calculations.

The source workbooks are committed unchanged. Checksums and quality findings are in `source_manifest.json`.

## Processed release files

- `processed/dldh_master_analysis.xlsx`: master analysis workbook; circular formula `Human Benchmark!AP88` repaired to `SUM(AP3:AP87)`.
- `processed/reported_harmonic_mean.csv`: the five Harmonic Mean values extracted directly from the submitted paper source.
- `processed/harmonic_mean_by_decade.csv`: 85 regenerated decade-method rows with the historical outcomes, Exact Match Precision, Exact Match Recall, and Harmonic Mean.
- `processed/harmonic_mean_gold_summary.csv`: source-preserving export of the historical calculation workbook's decade-level Gold Standard summary.
- `processed/harmonic_mean_reproduction.csv`: macro-averaged calculated values compared with the submitted paper at its displayed precision.
- `processed/benchmark_manual_scores.csv`: authoritative sentence-level counts, original Human benchmark word-list cells, and method-comparison outcomes for the 68 sentences. Sentence `1880_01` counts `Bier` in both compound tokens and therefore has five Latinisms. The original sentence-row counts remain in `sentence_row_gold_*` provenance columns.
- `processed/human_benchmark_word_lists.csv`: all 68 evaluated sentences with the Human benchmark category counts and the original Anglicism, Gallicism, Latinism, and Arabic word-list cells.
- `processed/human_benchmark_annotation_items.csv`: one row per lexical item transcribed from those word-list cells, with workbook row and source-cell provenance. It contains 132 listed items and does not infer unrecorded repeated token occurrences.
- `processed/human_benchmark_alignment_issues.csv`: the 15 sentence-category pairs where a reported count differs from the number of listed items. These rows require author adjudication before a token-level Human benchmark can be claimed.
- `processed/human_benchmark_authoritative_by_decade.csv`: direct machine-readable export of `Human Benchmark!B92:G108`, the workbook's authoritative decade summary.
- `processed/human_benchmark_confirmed_corrections.csv`: the author-confirmed reconciliation of sentence `1880_01` with summary cell `F94`, explicitly counting `Bier` in `Bierpanschprozesse` and `Bierexport`.
- `processed/human_benchmark_confirmed_totals.csv`: comparison of the 147-item sentence-row subtotal with the authoritative workbook-summary totals: 8 Anglicisms, 62 Gallicisms, 78 Latinisms, and 1 Arabic-origin occurrence (148 evaluated occurrences; 149 including Arabic).
- `processed/benchmark_metrics.csv`: post-submission accounting checks; these are not substituted for the paper's reported Harmonic Mean table.
- `processed/normalized_trends.csv`: rates stored in the master workbook for GPT-5.5 Classification with Large Batches and the Kaikki dictionary pipeline.
- `processed/lemma_frequency_trends.csv`: paper-reproduction and aligned-only sensitivity series for the Lemma-frequency language-model pipeline.
- `processed/lemma_classification_issues.csv`: row-level source-quality audit.
- `processed/figure4_relative_change.csv`: direct comparison of GPT-5.5 Classification with Large Batches and the Lemma-frequency language-model pipeline.

See [`../docs/human_benchmark.md`](../docs/human_benchmark.md) for the Human benchmark schemas, totals, and adjudication boundary.

## External sources

DeuParl-derived corpus files come from https://github.com/cyr19/syntaxchange and are pinned to commit `bed1b960bd714fec5d6a727426791a38ff50b5ea`. The downloader verifies every decade file.

The Kaikki dictionary pipeline uses https://kaikki.org/dictionary/German/. New downloads are hashed; the historical dump's retrieval date and checksum are missing.
