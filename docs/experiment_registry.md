# Experiment registry

This file should be updated before the final paper is submitted.

| Experiment ID | Method | Exact identifier | Context | Prompt | External lookup | Status |
|---|---|---|---:|---|---|---|
| dictionary_exact | Kaikki exact surface lookup | German Wiktionary dump | n/a | n/a | Kaikki dump | Implemented |
| gpt_5_4_mini_single | LLM sentence classifier | `openai/gpt-5.4-mini` through BuffedBy | 1 sentence | `sentence_level_three_categories.txt` | No | Code available |
| gpt_5_5_batch_50 | Historical interface experiment | **Add exact identifier** | 50 sentences | Historical batch prompt | Online verification requested | Results in workbook |
| gpt_5_5_single | Historical interface experiment | **Add exact identifier** | 1 sentence | Historical single prompt | Add exact setting | Results in workbook |

For every rerun, record the date, endpoint, model identifier, temperature, reasoning setting, maximum output tokens, prompt commit hash, and output file.
