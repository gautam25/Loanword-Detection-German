# GPT-5.5 Classification with Large Batches

This is a readability-only layout of the exact historical prompt in `gpt_5_5_large_batches.txt`. The wording, categories, rules, and output fields are unchanged. The experiment submitted 50 sentences per batch, although the prompt allows up to 100.

## Input

I will give you up to 100 German sentences. Please analyze them sentence by sentence.

## Task

Identify all **Anglicisms**, **Gallicisms**, and **Latinisms** occurring in each sentence.

## Definitions

- An **Anglicism** is a lexical borrowing that entered German from English and is recognized as an English-derived borrowing in German.
- A **Gallicism** is a lexical borrowing that entered German from French and is recognized as a French-derived borrowing in German.
- A **Latinism** is a lexical borrowing that entered German directly from Latin and is recognized as a Latin-derived borrowing in German.
- Count only words that can reasonably be classified as Anglicisms, Gallicisms, or Latinisms.
- Do not count words merely because English, French, or Latin appears somewhere in their deeper etymology.
- Do not count inherited Germanic vocabulary, even when it is cognate with English.
- Do not count proper names, place names, company names, trademarks, abbreviations, or personal names unless they function as established lexical borrowings in German.
- If a classification is disputed or uncertain, list the word in an “uncertain cases” section and do not count it.

## Research requirements

- Verify classifications through online etymological research.
- Prefer sources such as DWDS, Duden, Wiktionary, Pfeifer (*Etymologisches Wörterbuch des Deutschen*), and other reputable etymological references.
- Do not create or rely on a reusable lexicon across batches.
- Treat each batch independently.

## Counting rules

- Count every token occurrence separately.
- If the same Anglicism, Gallicism, or Latinism appears multiple times within a sentence, count each occurrence.
- Counts are based on word tokens, not unique word types.

## Output

Create one table with exactly these columns:

1. sentence
2. Word Count
3. Category
4. word count Anglicism
5. Anglicisms
6. word count Gallicism
7. Gallicisms
8. word count Latinism
9. Latinisms

## Formatting rules

- Preserve the original sentence text in the first column.
- List all identified Anglicisms, Gallicisms, and Latinisms in the corresponding columns.
- Count token occurrences, not unique word types.
- After the table, provide an “uncertain cases” section.

## Sentences

Here are the sentences:
