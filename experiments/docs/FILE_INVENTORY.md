# FILE INVENTORY — RU-SpellRAG (as of audit, 2026-11-27)

## Files inspected
| File / location | Type | Purpose | Status |
|---|---|---|---|
| `Same_Question__Different_Spelling__...pdf` (upload) | Paper PDF | Current manuscript, 8 sections, Tables I–V, Fig. 1, 11 refs | ✅ read in full; **not modified** |
| GitHub `Hassnain615/robustness-of-rag` @ `5118955` → `baseline_rag.ipynb` | Colab notebook (106 KB, with outputs) | Indexing (bge-m3 + Chroma), retrieval A, baseline generation, LLM judge, language detector, SCS, failure examples, baseline chart | ✅ inspected (not executed) |
| GitHub → `fix_rag.ipynb` | Colab notebook (140 KB, with outputs) | RU-Norm lexicon + normaliser, translation view C, A–E ablation with RRF, E generation, key-fact checker, A vs E comparison, manual check sheet export | ✅ inspected (not executed) |
| HF dataset `Hassnain615/Queries` | CSV, 220 rows × 9 cols (`query_id, qid, variant, query, gold_chunk_id, gold_answer, category, expected_reply_language`) | Released queries | 🟡 metadata only; download blocked from this workspace; no dataset card/license |

## Referenced but NOT available
| File | Referenced in | Purpose | Needed for |
|---|---|---|---|
| `knowledge_base.json` | both notebooks | 21 passages (`chunk_id, title, text`) | everything (R2–R9) |
| `queries.csv` (local copy) | both notebooks | same as HF | everything |
| Drive `ru_spellrag/answers.csv` | baseline nb | baseline (A) raw answers | R6, R8, R10 |
| Drive `ru_spellrag/judge.csv` | baseline nb | LLM-judge outputs | audit of §V-B |
| Drive `ru_spellrag/baseline_answers.csv`, `baseline_results.csv` | baseline nb | per-query A results | R6, R8 |
| Drive `ru_spellrag/translations.csv` | fix nb | view-C English translations | R3, R4, R2 |
| Drive `ru_spellrag/answers_fixed.csv` | fix nb | E raw answers (196 cached + 24 new) | I-1 check, R6, R7 |
| Drive `ru_spellrag/ablation_retrieval.csv` | fix nb | per-query ranks A–E | R6 |
| Drive `ru_spellrag/fixed_results.csv` | fix nb | per-query A vs E evaluation | R6, R8 |
| Drive `ru_spellrag/manual_check_fixed.csv` (+ your filled `my_label`) | fix nb | manual verification of E | integrity, R8 |
| Manual labels for baseline A | paper §IV-C | ground truth for checker | integrity |
| Scripts for McNemar, Table V, per-category Hit@1, retrieval consistency of E | paper §V–VI | analysis | I-2 |
| `baseline_chart.png`, `fixed_vs_baseline.png` | notebooks | figures | R10 |
| Paper source (LaTeX/Word) + BibTeX | — | editing the paper later | Step 3 |
| Full Aror prospectus | paper §III | larger corpus | R2 |

## Files created by this audit (in `audit/`)
| File | Purpose |
|---|---|
| `PROJECT_AUDIT.md` | Full audit (sections A–E, integrity findings, human tasks, resources) |
| `EXPERIMENT_TRACKER.md` | 11 recommendations, statuses, exact work |
| `FILE_INVENTORY.md` | This file |
| `EXECUTION_PLAN.md` | Prioritised plan |
