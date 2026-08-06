# Data

## Immutable author-supplied sources

- `source/spelling_corrected_modernized_sentences.xlsx`: 12,444 corrected sentences on 17 decade sheets; exact row-order export of the master's corrected-sentence columns after Excel quote normalization.
- `source/lemma_frequency_data.xlsx`: 50,489 decade-specific rows with class, source, and uncertainty reason. Its 20,089 distinct lemma-POS keys include one blank key, leaving 20,088 nonblank unique units.

The source workbooks are committed unchanged. Checksums and quality findings are in `source_manifest.json`.

## Processed release files

- `processed/dldh_master_analysis.xlsx`: master analysis workbook; circular formula `Human Benchmark!AP88` repaired to `SUM(AP3:AP87)`.
- `processed/benchmark_manual_scores.csv` and `benchmark_metrics.csv`: reproducible 68-sentence benchmark tables.
- `processed/normalized_trends.csv`: GPT-5.5 batch-50 and exact-dictionary rates stored in the master workbook.
- `processed/lemma_frequency_trends.csv`: historical-as-stored and aligned-only lemma trend series.
- `processed/lemma_classification_issues.csv`: row-level source-quality audit.
- `processed/figure4_relative_change.csv`: direct GPT batch-50 versus lemma-frequency report comparison.

## External sources

DeuParl-derived corpus files come from https://github.com/cyr19/syntaxchange and are pinned to commit `bed1b960bd714fec5d6a727426791a38ff50b5ea`. The downloader verifies every decade file.

The exact dictionary baseline uses https://kaikki.org/dictionary/German/. New downloads are hashed; the historical dump's retrieval date/hash is missing.
