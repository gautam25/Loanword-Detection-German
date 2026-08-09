# Human benchmark count correction

The master workbook's authoritative decade summary (`Human Benchmark!D92:G108`) records 148 Anglicism, Gallicism, and Latinism occurrences. Its evaluated sentence-row count cells sum to 147 because `H13` records four Latinisms for sentence `1880_01`, while summary cell `F94` implies five in that sentence and six across 1880. Both authors confirmed the reconciliation: the historically annotated component `Bier` occurs once in `Bierpanschprozesse` and once in `Bierexport`.

The corrected report total is therefore:

- 8 Anglicisms;
- 62 Gallicisms;
- 78 Latinisms;
- 148 evaluated Anglicism, Gallicism, and Latinism occurrences;
- 1 Arabic-origin occurrence, excluded from the comparative total;
- 149 occurrences when Arabic is included.

The author-confirmed reconciliation is machine-readable in `data/processed/human_benchmark_confirmed_corrections.csv`. The authoritative workbook summary is exported in `data/processed/human_benchmark_authoritative_by_decade.csv`, and the sentence-row/summary comparison is regenerated in `data/processed/human_benchmark_confirmed_totals.csv`. The original workbook and submitted source are preserved unchanged for provenance.

All occurrences of the evaluated total in the revised report read 148, including the abstract, Section 3.2, Table 2, and Section 6.3 (Limitations). The verified PDF is preserved at `paper/revised/report_corrected_148.pdf`. This count correction does not change the reported Harmonic Mean values because those values already reproduce from the historical method-outcome calculation table.
