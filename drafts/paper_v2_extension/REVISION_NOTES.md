# Revision notes — paper v2 (draft of 2026-11-28)

## Status
- **Original paper:** transcribed into LaTeX. All original text, numbers, tables (I–V), Fig. 1 and the 11 references are kept as printed, apart from formatting.
- **New results:** **none yet.** The new experiments have not been run yet, so every new number is a red PENDING placeholder. Nothing was estimated or filled in from memory.
- **New content that is final now** (it describes design and verified facts, not results): RQ4, the held-out and larger-corpus design (§III), the frozen lexicon (§IV-B), the additional-experiment design (§IV-D), the pipeline figure, the human language-labelling design, the McNemar note, the qualitative examples (`tab10_qualitative.tex`, copied from saved notebook outputs), extra limitations, and 6 new references.

## Corrections to check
| ID | Where | Issue | Action |
|---|---|---|---|
| I-10 | A-vs-E table (`tab4_A_vs_E.tex`) and generation table (`tab7_generation.tex`), E "don't know" | The saved notebook output shows the E reply to Q07_EN as `I don’t know.` with a curly apostrophe. The counting pattern only matched a straight apostrophe, so E/EN shows 0 instead of 1 and All shows 3 instead of 4. Accuracy is not affected. | Run `scripts/05_reproduce_paper_numbers.py` (extra block `abstain_v2`) on `fixed_results.csv`. If confirmed, change the two cells and delete the dagger note. Also check A's count the same way. |
| I-8 | §V-A "13 English questions answered in Roman Urdu" | from the word-list check only | confirm with human labels (`32_language_eval.py`) or reword |
| Fig. 1 | — | redrawn from the printed values; matches the original figure | none |

## Where each PENDING value will come from (ru_spellrag_v2 scripts)
| Paper location | Value | Script → output file |
|---|---|---|
| Abstract, conclusion | summary sentences | write last, from the items below |
| §III held-out | N students, N queries, N excluded | `51_ingest_student_sheets.py` → `data/heldout/ingest_report.json`, `excluded_rows.csv` |
| §III larger corpus | N passages, gold labels | `40_build_corpus.py` → `corpus_large_report.md`; `42_ingest_gold_labels.py` |
| §V-D text + `tab7_generation.tex` | 95% CIs for A, E, E−A | `31_bootstrap_ci.py --source original` → `outputs/stats/bootstrap_original.csv` |
| `tab6_retrievers.tex` | BM25, mE5, reranker | `10_retrieval.py --retrievers bge-m3,e5,bm25 --rerank …` → `outputs/retrieval/small__original/summary.csv` |
| `tab7_generation.tex` | E 5 runs, C alone, oracle | `21_generate.py` → `30_evaluate_answers.py` (+ manual check) → `34_repeat_runs.py`, `31_bootstrap_ci.py --source scored` |
| §V Run-to-run | mean ± SD, flips, κ, cache check | `34_repeat_runs.py`; `02_audit_e_cache.py` stage 2 |
| `tab8_large_heldout.tex` | larger corpus, held-out | `10_retrieval.py --corpus large` / `--queryset heldout`, `21_generate.py`, `30` |
| `tab9_…` agreement table | spelling variation, lexicon coverage | `52_annotator_agreement.py` |
| `tab9_…` language table | human language labels, κ | `32_language_eval.py score` |
| `tab9_…` cost table | tokens, latency | `33_cost_latency.py` (+ `timing.json` from `10_retrieval.py`) |
| `tab10_qualitative.tex` last row | an example fixed by E | `fixed_results.csv` (A wrong, E right) |
| references.bib | reranker model-card access date | date you cite it |

## New references (please verify each entry before submission)
Robertson & Zaragoza 2009 (BM25); Wang et al. 2024 (multilingual E5, arXiv:2402.05672); BAAI bge-reranker-v2-m3 model card; McNemar 1947; Efron & Tibshirani 1993; Cohen 1960.
