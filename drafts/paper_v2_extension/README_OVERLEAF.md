# Overleaf project — "Same Question, Different Spelling" (revision draft v2)

## Open in Overleaf
1. Overleaf → **New Project → Upload Project** → choose `paper_v2_overleaf.zip`.
2. Menu → Settings: **Compiler = pdfLaTeX**, **Main document = main.tex**, TeX Live = latest. (IEEEtran is built into Overleaf.)
3. Recompile. The last page shows a red box with the number of PENDING items still open.

## Structure
```
main.tex                 preamble, revision macros, section includes
sections/00..08_*.tex     one file per section (original text + revisions)
tables/tab*.tex           Tables I-V (original values) and VI-XII (revision)
figures/fig_pipeline.tex  new TikZ pipeline figure
figures/fig1_*.tex        original Fig. 1 redrawn with pgfplots (values from the paper)
references.bib            11 original references + 6 new
REVISION_NOTES.md         what changed, what is pending, where each number will come from
```

## Markup
- `\rev{...}` new or changed text → **blue** while `\showrevisionstrue` (main.tex). For a clean copy: `\showrevisionsfalse`.
- `\pending{...}` / `\PN` → **red** placeholder. Replace only with a value taken from a saved output file (see REVISION_NOTES.md). Never type an estimate.
- Before submission: zero PENDING items, `\showrevisionsfalse`, and check page limits for the venue.

## Note on the local test build
This project was test-compiled with pdfLaTeX without IEEEtran installed, using a fallback two-column `article` layout (9 pages, no errors, no undefined references or citations). On Overleaf it uses the real IEEEtran conference class, so page breaks and float placement will differ.
