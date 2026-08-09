# Terminology used in the submitted paper

The submitted paper is the terminology authority for this repository. Repository prose, tables, and figure labels use the following method names exactly:

1. GPT-5.5 Classification with Large Batches
2. GPT-5.5 Classification with Small Batches
3. GPT-5.4 mini Classification with Small Batches
4. Lemma-frequency language-model pipeline
5. Kaikki dictionary pipeline
6. Human benchmark

The paper defines a large batch as 50 sentences per prompt and a small batch as one sentence per prompt. `GPT-5.5` and `GPT-5.4 mini` are the only model-name forms used in repository prose.

## Evaluation terms

The Model Comparison section uses these terms:

- exact match
- category error
- missing
- false positive
- Exact Match Precision
- Exact Match Recall
- Harmonic Mean

The paper's equations are:

```text
Exact Match Precision = EM / (EM + CE + FP)
Exact Match Recall = EM / (EM + CE + M)
Harmonic Mean = 2 * (EM Precision * EM Recall) / (EM Precision + EM Recall)
```

Here, EM is Exact Match, CE is Category Error, M is Missing, and FP is False Positive.

The historical calculation workbook uses the label `Exact Match normalized` for the same quantity called `Harmonic Mean` in the submitted paper. It is a historical alias, not a separate evaluation measure. Repository prose uses `Harmonic Mean`.

## Loanword terms

The four categories are Anglicisms, Gallicisms, Latinisms, and Arabic-origin borrowings. Classification follows the immediate donor language rather than the deepest etymological origin. The analysis is conducted at token level, repeated occurrences are counted separately, compounds are treated as single lexical units when they contain a clearly borrowed component, and uncertain cases are recorded separately. A borrowed component is counted once per compound token; the same component in two distinct compound tokens contributes two occurrences. This is the author-confirmed rule used for `Bier` in `Bierpanschprozesse` and `Bierexport` in Human benchmark sentence `1880_01`.

The paper uses `lemma--part-of-speech (POS) unit` on first mention and `lemma--POS unit` thereafter. In rendered repository prose these appear as “lemma–part-of-speech (POS) unit” and “lemma–POS unit.”

## Machine-readable identifiers

The following stable identifiers remain in code and CSV files so that existing results can be regenerated. They are implementation identifiers, not alternative method names.

| Identifier | Paper terminology |
|---|---|
| `gpt_5_5_batch_50` | GPT-5.5 Classification with Large Batches |
| `gpt_5_5_single` | GPT-5.5 Classification with Small Batches |
| `gpt_5_4_mini_single` | GPT-5.4 mini Classification with Small Batches |
| `lemma_frequency` | Lemma-frequency language-model pipeline |
| `dictionary_exact` | Kaikki dictionary pipeline |

Legacy workbook column names such as `wrong_category`, `extra`, and `missed` are retained because changing source-workbook fields would break provenance. In repository prose they are described as category error, false positive, and missing.
