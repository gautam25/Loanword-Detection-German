# Reproducibility status

The repository separates source-preserving report reproduction from quality-controlled sensitivity analysis. Historical evidence is never silently corrected or invented.

## Reproduced from committed inputs

- 17 decades from 1860 through 2020.
- 12,444 spelling-corrected sentences: 750 per standard decade and all 444 available sentences from the 1940s.
- 369,467 tokens using the master workbook's stored word counts.
- 121,609 content-word occurrences, 19,801 distinct lemma strings, and 20,089 distinct lemma–POS units reported in the paper; the source workbook represents these units with 50,489 decade-specific frequency rows.
- 68 Human benchmark sentences, 2,050 tokens, and an authoritative workbook-summary total of 148 evaluated Anglicism, Gallicism, or Latinism occurrences.
- The Human benchmark's original category-specific word-list cells, released at sentence and normalized item level with workbook-cell provenance.
- The submitted paper's five reported Harmonic Mean values, extracted directly from `paper/submitted/experiments.tex` and independently reproduced from the original historical calculation workbook.
- Sentence-level benchmark score tables for the four methods stored in the master workbook.
- The relative-change series for GPT-5.5 Classification with Large Batches and the Lemma-frequency language-model pipeline, regenerated directly from the two source workbooks.
- The submitted LaTeX source, figure assets, and figure-generation scripts.
- The verified revised report with 148 in the abstract, Section 3.2, Table 2, and Section 6.3.
- The exact historical prompt used for the Lemma-frequency language-model pipeline, with its SHA-256 recorded in `data/source_manifest.json`.
- The exact historical prompt used for GPT-5.5 Classification with Large Batches, with its SHA-256 recorded in `data/source_manifest.json`.

Run `python scripts/validate_repository.py` to check these invariants, source checksums, formulas, notebooks, and committed CSV regeneration.

## Harmonic Mean calculation source

`data/source/harmonic_mean_calculations.xlsx` preserves the historical calculation workbook byte-for-byte. `Tabelle3` contains the exact match, missing, false positive, and category error counts for five methods across 17 decades. `Harmonic Mean` calculates Exact Match Precision and Exact Match Recall per decade and labels their Harmonic Mean as `Exact Match normalized`. The reported result is the macro-average of the 17 decade-level Harmonic Mean values; undefined zero-prediction cases are treated as zero.

`scripts/extract_harmonic_mean_calculations.py` generates:

- `harmonic_mean_by_decade.csv`, containing all 85 method-decade calculations;
- `harmonic_mean_gold_summary.csv`, preserving the workbook's Gold Standard summary;
- `harmonic_mean_reproduction.csv`, comparing the calculated macro-averages with the submitted paper's displayed values.

All five reported values reproduce at the precision printed in the paper. The calculation formulas reference the method-outcome counts in `Tabelle3`, not the Gold Standard summary cells.

The master workbook's authoritative decade summary, `Human Benchmark!D92:G108`, contains 8 Anglicisms, 62 Gallicisms, 78 Latinisms, and 1 Arabic-origin occurrence. Its evaluated sentence-row cells instead sum to 8, 62, 77, and 1. The difference occurs only in 1880: summary cell `F94` records six Latinisms while the four evaluated sentence rows total five. Both authors confirmed that the historically annotated component `Bier` is counted once in each of the two distinct compound tokens `Bierpanschprozesse` and `Bierexport`. The authoritative total is therefore 148 evaluated occurrences, or 149 including Arabic. The source workbook is not overwritten.

## Human benchmark annotation availability

The Human benchmark is not limited to binary sentence labels. Its actual annotated words survive in `data/processed/dldh_master_analysis.xlsx`, sheet `Human Benchmark`, and are exported in:

- `human_benchmark_word_lists.csv`: all 68 evaluated sentences with reported counts and original word-list cells;
- `human_benchmark_annotation_items.csv`: 132 lexical items transcribed from those cells, with source-cell provenance;
- `human_benchmark_alignment_issues.csv`: 15 sentence-category count/word-list disagreements requiring author adjudication.
- `human_benchmark_authoritative_by_decade.csv`: direct export of the authoritative workbook summary;
- `human_benchmark_confirmed_corrections.csv`: the author-confirmed 1880 reconciliation with source-cell provenance and explicit occurrences;
- `human_benchmark_confirmed_totals.csv`: the sentence-row and authoritative totals side by side.

The sentence-row cells total 8 Anglicisms, 62 Gallicisms, 77 Latinisms, and 1 Arabic occurrence; the authoritative workbook summary contains 8, 62, 78, and 1. The word-list cells explicitly contain 6 Anglicism, 54 Gallicism, 71 Latinism, and 1 Arabic items. Every positive sentence-category pair has a nonempty word list. The authoritative benchmark score export applies only the confirmed `Bier` reconciliation, retains the original row values in provenance columns, and flags the remaining unresolved cases. See `docs/human_benchmark.md`.

## Corrected-sentence source

`data/source/spelling_corrected_modernized_sentences.xlsx` contains the exact 17-sheet input used for lemma extraction and dictionary lookup. After removing Excel's outer-quote/escaped-quote representation, all 12,444 rows match the corresponding corrected-sentence columns in the master workbook in row order. The workbook does not contain the transformation rules or a change log from historical to modern spelling.

## Lemma-frequency language-model pipeline source and quality flags

`data/source/lemma_frequency_data.xlsx` is preserved byte-for-byte. The paper reports 20,089 distinct lemma–POS units. The workbook-level audit shows that this total includes one blank NOUN unit, leaving 20,088 nonblank units. The audit also found:

- two rows with blank input and returned lemmas but a `Latinism` label;
- 206 other rows where the classifier-returned lemma differs from the input, including one contiguous 200-row block in the 1980 sheet;
- 343 lemma–POS units whose stored class differs across decades.

Every affected row is listed in `data/processed/lemma_classification_issues.csv`. `lemma_frequency_trends.csv` includes two explicit policies:

- `as_stored`: historical row-wise values used for report reproduction;
- `aligned_only`: a sensitivity series excluding blank/misaligned returned-lemma rows.

The aligned-only series does not resolve cross-decade class inconsistencies; doing so would require author adjudication. The paper-reproduction comparison uses `as_stored` and records that policy in every Lemma-frequency language-model pipeline row.

The row-alignment sensitivity is concentrated in 1980: `as_stored` includes 9 Anglicism, 28 Gallicism, and 86 Latinism token occurrences attached to misaligned returned lemmas. Two blank-lemma rows add one Latinism occurrence in 1900 and one in 2010. Both policies remain available so the historical chart and the data-quality effect are independently inspectable.

## Source pinning

New corpus downloads are pinned to syntaxchange commit `bed1b960bd714fec5d6a727426791a38ff50b5ea` and verified by SHA-256. It reproduces the published sample size and token total, but the original historical source commit was not recorded.

## Known historical gaps

- exact identifiers and dates for the two manual GPT-5.5 runs;
- historical Kaikki retrieval date and dump checksum;
- historical `de_core_news_lg` package version;
- raw model request/response logs and request identifiers;
- finalized token-level Human benchmark alignments for the 15 flagged count/word-list disagreements.

The submitted LaTeX source is now preserved in `paper/submitted/`; this previously missing item is resolved. The archive checksum is recorded in `paper/submitted/SOURCE_ARCHIVE_SHA256.txt`.

The exact prompt for GPT-5.5 Classification with Large Batches is preserved in `prompts/gpt_5_5_large_batches.txt`. The condition used 50 sentences per batch even though the prompt states that it accepts up to 100 sentences. A one-page layout is provided in `prompts/gpt_5_5_large_batches_readable.md`; it changes presentation only and is not a separate experimental prompt. The exact historical prompt for GPT-5.5 Classification with Small Batches has not been independently supplied and is not inferred from the large-batch prompt.

## Post-submission accounting checks

`data/processed/benchmark_metrics.csv` contains additional detection and strict-category calculations introduced during repository reconstruction. These labels do not occur in the submitted paper's Model Comparison section and are not substituted for its reported results. The paper's evaluation terms are exact match, category error, missing, false positive, Exact Match Precision, Exact Match Recall, and Harmonic Mean.

Use `python scripts/validate_repository.py --strict-provenance` for an archival gate. It intentionally fails while these warnings and source-quality issues remain unresolved.
