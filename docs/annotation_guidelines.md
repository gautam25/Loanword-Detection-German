# Annotation guidelines

## Scope

Annotate established lexical borrowings in German from four donor languages: English, French, Latin, and Arabic.

## Core decision rule

Classify a word by the **immediate donor language through which it entered German**, not by its ultimate historical root. A word with an Arabic or Latin ancestor is not automatically an Arabic-origin word or Latinism if German borrowed it through French or another language.

## Counting unit

Count token occurrences. Repeated occurrences in the same sentence are counted repeatedly. The benchmark should retain one row per annotated occurrence in a future token-level version.

## Exclusions

Do not count:

- inherited Germanic vocabulary;
- proper names, people, places, institutions, parties, companies, or trademarks;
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

## Agreement procedure

1. Two annotators independently label a shared subset.
2. Agreement is calculated before discussion.
3. Disagreements are adjudicated and the reason is recorded.
4. The final benchmark distinguishes original labels from adjudicated labels.
