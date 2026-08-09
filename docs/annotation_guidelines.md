# Annotation guidelines

## Scope

Define a loanword as an established lexical item that entered German from another language. Annotate Anglicisms, Gallicisms, Latinisms, and Arabic-origin borrowings.

## Core decision rule

Classify a word by the **immediate donor language** rather than the deepest etymological origin. Anglicisms entered German from English, Gallicisms from French, and Latinisms directly from Latin. A word with an Arabic or Latin ancestor is not automatically an Arabic-origin borrowing or Latinism if German borrowed it through French or another language.

## Counting unit

Conduct the analysis at token level. Count repeated occurrences separately. Treat compounds as single lexical units and count them when they contain a clearly borrowed component.

## Exclusions

Do not count:

- inherited Germanic vocabulary;
- personal names, place names, organizations, institutions, political parties, companies, and trademarks;
- abbreviations and document numbers;
- words whose only connection to a donor language is a distant etymological ancestor;
- disputed items without sufficient evidence.

## Uncertain cases

Use `uncertain` when Duden, DWDS, and Wiktionary do not support a confident immediate-donor classification. Uncertain items are not counted as positive examples in category evaluation.

## Sources

Record the consulted source for every lemma-level decision:

1. Duden
2. DWDS
3. German or English Wiktionary

Where possible, record the entry URL and consultation date in the annotation table.

## Historical Human benchmark record

The original Human benchmark category counts and annotated word-list cells are preserved in the master workbook and exported in `data/processed/human_benchmark_word_lists.csv`. The normalized item transcription is in `human_benchmark_annotation_items.csv`.

Fifteen sentence-category pairs have different reported counts and word-list lengths. They are listed in `human_benchmark_alignment_issues.csv` and must not be silently expanded into token occurrences. See `docs/human_benchmark.md`.

## Recommended future agreement procedure

1. Two annotators independently label a shared subset.
2. Agreement is calculated before discussion.
3. Disagreements are adjudicated and the reason is recorded.
4. The final benchmark distinguishes original labels from adjudicated labels.
