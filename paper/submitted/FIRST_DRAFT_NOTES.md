# First-draft checklist

This draft is intentionally complete enough for group revision, but the following items must be checked before submission:

1. Add final author emails and confirm the institutional line in `main.tex`.
2. Record the exact identifiers and execution dates for the two historical stronger-model conditions.
3. Verify that the contribution statement accurately reflects the final division of work.
4. Add independent annotation of a benchmark subset and inter-annotator agreement if time permits.
5. Replace the reconstructed sentence-level benchmark counts with token-level aligned evaluation when available.
6. Confirm that all figures can be regenerated from the final GitHub repository.
7. Re-run the cleaned notebooks from a fresh Colab runtime and update numbers if outputs change.
8. Proofread the final paper jointly and remove all draft notes.


## Revision 2
- Added the spaCy unique-lemma and frequency pipeline, including POS/NER filtering, scale statistics, context-independence assumption, and denominator definition.
- Added a limitation that the historical decade workbook contains conflicting repeated lemma labels; these are excluded from benchmark results.
- Replaced the main trend figure with cropped figures from Progress Report II, slides 15 and 16.

## Final-presentation revision
- Treated `Final Presentation-1(1).pptx` as the latest analytical deck and used the expanded word-frequency condition.
- Added the lemma-frequency gold-positive breakdown (60% correct, 7% wrong category, 33% missed); false positives were not available.
- Corrected the classification-unit count to 20,089 unique lemma+POS units from the workbook (the slide displayed 20,198).
- Added the high-frequency word analysis and corrected author contributions: Angelina produced the graphs and led the analysis; Gautam contributed to formulation and wording.

- Added the lemmatised frequency analysis as a third series in the main four-panel trend figure, using the cleaned final-presentation totals and full-corpus token denominators.
