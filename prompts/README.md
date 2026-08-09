# Prompts

The files in this directory distinguish preserved historical prompts from prompts reconstructed for new reruns.

| File | Role |
|---|---|
| `gpt_5_5_large_batches.txt` | Exact historical prompt supplied by the author for GPT-5.5 Classification with Large Batches; 50 sentences were submitted per batch. |
| `gpt_5_5_large_batches_readable.md` | One-page readability layout of the same historical wording; not a separate experimental prompt. |
| `lemma_classification.txt` | Exact historical prompt supplied by the author for the Lemma-frequency language-model pipeline. |
| `sentence_level_three_categories.txt` | Reconstructed structured prompt for a new three-category sentence-level rerun. |
| `sentence_level_four_categories.txt` | Reconstructed structured prompt for a new four-category sentence-level rerun; not the historical large-batch condition. |

The historical sentence-level GPT methods classified Anglicisms, Gallicisms, and Latinisms. Arabic-origin borrowings were additionally considered in the Kaikki dictionary pipeline and the Lemma-frequency language-model pipeline, but Arabic was not an output category in the sentence-level GPT methods.
