# Reproducibility status

The repository separates source-preserving report reproduction from quality-controlled sensitivity analysis. Historical evidence is never silently corrected or invented.

## Reproduced from committed inputs

- 17 decades from 1860 through 2020.
- 12,444 spelling-corrected sentences: 750 per standard decade and all 444 available sentences from the 1940s.
- 369,467 tokens using the master workbook's stored word counts.
- 20,089 recorded lemma-POS keys represented by 50,489 decade-specific frequency rows; one key is blank, leaving 20,088 nonblank unique units.
- 68 benchmark sentences and 147 evaluated English/French/Latin gold occurrences.
- Sentence-level benchmark score tables for four stored methods.
- Figure 4's GPT-5.5 batch-50 and lemma-frequency relative-change series, regenerated directly from the two source workbooks.

Run `python scripts/validate_repository.py` to check these invariants, source checksums, formulas, notebooks, and committed CSV regeneration.

## Corrected-sentence source

`data/source/spelling_corrected_modernized_sentences.xlsx` contains the exact 17-sheet input used for lemma extraction and dictionary lookup. After removing Excel's outer-quote/escaped-quote representation, all 12,444 rows match the corresponding corrected-sentence columns in the master workbook in row order. The workbook does not contain the transformation rules or a change log from historical to modern spelling.

## Lemma-frequency source and quality flags

`data/source/lemma_frequency_data.xlsx` is preserved byte-for-byte. Its 20,089 distinct lemma-POS keys include one blank NOUN key, so it contains 20,088 nonblank unique units. The audit also found:

- two rows with blank input and returned lemmas but a `Latinism` label;
- 206 other rows where the classifier-returned lemma differs from the input, including one contiguous 200-row block in the 1980 sheet;
- 343 lemma-POS units whose stored class differs across decades.

Every affected row is listed in `data/processed/lemma_classification_issues.csv`. `lemma_frequency_trends.csv` includes two explicit policies:

- `as_stored`: historical row-wise values used for report reproduction;
- `aligned_only`: a sensitivity series excluding blank/misaligned returned-lemma rows.

The aligned-only series does not resolve cross-decade class inconsistencies; doing so would require author adjudication. Figure 4 uses `as_stored` and records that policy in every lemma-frequency row.

The row-alignment sensitivity is concentrated in 1980: `as_stored` includes 9 Anglicism, 28 Gallicism, and 86 Latinism token occurrences attached to misaligned returned lemmas. Two blank-lemma rows add one Latinism occurrence in 1900 and one in 2010. Both policies remain available so the historical chart and the data-quality effect are independently inspectable.

## Source pinning

New corpus downloads are pinned to syntaxchange commit `bed1b960bd714fec5d6a727426791a38ff50b5ea` and verified by SHA-256. It reproduces the published sample size and token total, but the original historical source commit was not recorded.

## Known historical gaps

- exact identifiers and dates for the two manual GPT-5.5 runs;
- historical Kaikki retrieval date and dump checksum;
- historical `de_core_news_lg` package version;
- raw model request/response logs and request identifiers;
- token-level adjudicated benchmark alignments;
- the final report's actual LaTeX/Overleaf source.

Use `python scripts/validate_repository.py --strict-provenance` for an archival gate. It intentionally fails while these warnings and source-quality issues remain unresolved.
