# Experiment registry

| Experiment ID | Method | Identifier/source | Context | Prompt | Reproducibility status |
|---|---|---|---:|---|---|
| `dictionary_exact` | Kaikki exact surface lookup | Historical dump identifier missing | n/a | n/a | Code/results available; historical dump metadata missing |
| `gpt_5_4_mini_single` | API sentence classifier | `openai/gpt-5.4-mini` through BuffedBy | 1 sentence | `sentence_level_three_categories.txt` | Code/benchmark available; raw checkpoint requested |
| `gpt_5_5_batch_50` | Historical manual interface run | Exact identifier not preserved | 50 sentences | Historical detailed batch prompt | Master workbook results available; exact rerun unavailable |
| `gpt_5_5_single` | Historical manual interface run | Exact identifier not preserved | 1 sentence | Historical detailed single prompt | Benchmark results available; exact rerun unavailable |
| `lemma_frequency` | Lemma-POS classification | Author workbook, exact model identifier not preserved | 200 units | `lemma_classification.txt` | Full classification workbook committed; raw responses missing; quality flags published |

For every new rerun, record UTC timestamp, endpoint, exact model identifier, temperature/reasoning settings, maximum output tokens, prompt SHA-256, code commit, input/output checksums, spaCy metadata where applicable, and raw output path.

Machine-readable source/gap metadata are in `data/source_manifest.json`.
