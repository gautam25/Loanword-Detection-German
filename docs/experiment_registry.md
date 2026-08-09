# Experiment registry

| Experiment ID | Method | Identifier/source | Context | Prompt | Reproducibility status |
|---|---|---|---:|---|---|
| `dictionary_exact` | Kaikki dictionary pipeline | Historical dump identifier missing | n/a | n/a | Code/results available; historical dump metadata missing |
| `gpt_5_4_mini_single` | GPT-5.4 mini Classification with Small Batches | Author-reported model name; exact API route not archived | 1 sentence | `sentence_level_three_categories.txt` | Parsed prediction words and Human benchmark results available; raw request/response checkpoint missing |
| `gpt_5_5_batch_50` | GPT-5.5 Classification with Large Batches | Exact identifier not preserved | 50 sentences | Exact historical `gpt_5_5_large_batches.txt` supplied by the author | Parsed prediction words, Human benchmark results, and exact prompt available; exact model rerun unavailable |
| `gpt_5_5_single` | GPT-5.5 Classification with Small Batches | Exact identifier not preserved | 1 sentence | Historical detailed small-batch prompt | Parsed prediction words and Human benchmark results available; exact rerun unavailable |
| `lemma_frequency` | Lemma-frequency language-model pipeline | GPT-5.5; exact identifier not preserved | 200 lemma–POS units | Exact historical `lemma_classification.txt` supplied by the author | Full classification workbook and exact prompt committed; raw responses missing; quality flags published |

For every new rerun, record UTC timestamp, endpoint, exact model identifier, temperature/reasoning settings, maximum output tokens, prompt SHA-256, code commit, input/output checksums, spaCy metadata where applicable, and raw output path.

Machine-readable source/gap metadata are in `data/source_manifest.json`.

The Method column follows the submitted paper exactly. Experiment IDs are stable machine-readable identifiers and are mapped in `docs/terminology.md`.
