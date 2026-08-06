# Submitted paper source

This directory contains the LaTeX source and figure assets supplied in `LLM_Based_Loanword_Detection_in_German_Parliamentary_Debates__1860__2020__1_.zip`. The files from that archive are preserved unchanged. This README and `SOURCE_ARCHIVE_SHA256.txt` were added to document their provenance.

- Main document: `main.tex`
- Compiler specified by the supplied source: pdfLaTeX
- Source archive SHA-256: `59f6d460e5a60183c8ae07388d1654fcb3bcde82999af7183f4bcd8c0d1a26fc`

Build in Overleaf by uploading the original ZIP and choosing `main.tex` with pdfLaTeX. With a complete local TeX Live installation, run:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The paper source is the terminology authority for repository prose. See [docs/terminology.md](../../docs/terminology.md) for the exact mapping between paper terminology and stable machine-readable identifiers.
