# DATA MANIFEST — RU-SpellRAG v2
Status as of 2026-11-27. ✅ present & verified · ⬜ expected from you · 🔧 produced by scripts · 🔒 read-only (scripts refuse to write there)

> Every ⬜ item still has to be added to the project and blocks the step listed next to it.

## 1. Code and frozen method (present)
| Path | Status | Origin | SHA-256 (first 16) |
|---|---|---|---|
| `original/baseline_rag.ipynb` | ✅ 🔒 | GitHub `Hassnain615/robustness-of-rag` @ `5118955` | `4c56e6726641cef8` |
| `original/fix_rag.ipynb` | ✅ 🔒 | same | `460c07bfc319abb2` |
| `src/rsr/ru_norm_v1.py` | ✅ frozen | verbatim from fix_rag.ipynb cell 6 — 120 canonical forms, **175 variants** (matches paper) | `a6ef8685154308e1` |
| `src/rsr/prompts_v1.py` | ✅ frozen | generation PROMPT (identical in both notebooks, verified), TRANSLATE, JUDGE | `4fe05b4db4a14ceb` |
| `src/rsr/checker_v1.py` | ✅ frozen | key-fact checker, 55 questions + 2 forbidden patterns | `a09c9522dc71e58d` |
| `src/rsr/langdetect_v1.py` | ✅ frozen | word-list detector, threshold 0.12 | `b36538b3b4be6853` |

The frozen files were extracted programmatically (not retyped) and are regression-tested against strings visible in the notebooks' saved outputs (`tests/test_frozen_v1.py`). **Freeze date of RU-Norm v1: 2026-11-27.** It must not be edited before or after the held-out collection.

## 2. Inputs you must upload
| Put it at | What | Where it is now | Needed for | Status |
|---|---|---|---|---|
| `data/original/knowledge_base.json` 🔒 | 21 passages (`chunk_id,title,text`) | your Colab session / computer (not released) | everything | ⬜ **BLOCKER** |
| `data/original/queries.csv` 🔒 | 220 queries, 8 columns | HF `Hassnain615/Queries` (download from the HF "Files" tab) or your copy | everything | ⬜ **BLOCKER** |
| `data/original_outputs/translations.csv` 🔒 | view-C translations (`query_id,out`) | Drive `MyDrive/ru_spellrag/` | E runs, C-alone, replication | ⬜ **BLOCKER** |
| `data/original_outputs/answers_fixed.csv` 🔒 | E answers incl. 196 cached | Drive | I-1 audit | ⬜ |
| `data/original_outputs/fixed_results.csv` 🔒 | per-query A vs E evaluation | Drive | context cross-check, CIs, reproduction | ⬜ **BLOCKER** for E run 1 cross-check |
| `data/original_outputs/baseline_results.csv` 🔒 | per-query baseline + judge | Drive | reproduction, A cross-check | ⬜ |
| `data/original_outputs/ablation_retrieval.csv` 🔒 | A–E per-query metrics (1,100 rows) | Drive | replication check, CIs | ⬜ |
| `data/original_outputs/answers.csv`, `judge.csv`, `baseline_answers.csv` 🔒 | raw baseline answers, judge outputs | Drive | audit | ⬜ |
| `data/original_outputs/manual_check_fixed.csv` 🔒 (+ your filled labels) | manual verification of E | Drive / your Excel | integrity | ⬜ |
| `data/original_outputs/manual_labels_baseline.*` | your manual labels for A (any format) | your files | integrity (I-2) | ⬜ |
| `data/original_outputs/*` analysis sheets | whatever you used for McNemar / Table V | your files | integrity (I-2) | ⬜ optional |
| `data/prospectus/prospectus.pdf` | full Aror prospectus | you (decision 5) | R2 | ⬜ |
| `data/prospectus/manual_tables/*.txt` | tables that are images in the PDF, typed by hand (line 1 = title) | you — you already typed some for the 21 passages | R2 | ⬜ |
| `data/prospectus/exclude_pages.txt` | page numbers covered by the 21 passages | you | R2 | ⬜ optional |
| `data/heldout/raw/S*.xlsx` | completed student workbooks | students | R1, R11 | ⬜ (after collection) |

## 3. Files produced by scripts (🔧)
| Path | Script | Contents |
|---|---|---|
| `data/MANIFEST_CHECKSUMS.json` | 01 | checksums, row counts, problems |
| `outputs/audit/e_cache_audit.md` | 02 | I-1 investigation |
| `outputs/audit/retrieval_replication.md` | 03 | per-query replication check |
| `outputs/audit/paper_reproduction.md` | 05 | every printed number vs recomputed |
| `outputs/retrieval/<corpus>__<queryset>[__tag]/` | 10 | rankings, per-query metrics, summary, timing |
| `outputs/translations/heldout.{jsonl,csv}` | 20 | held-out translations + call log |
| `outputs/generation/<corpus>__<queryset>/<SYS>_run<k>.{jsonl,csv}` | 21 | answers + per-call log (tokens, latency, model, time) |
| `…/<SYS>_run<k>_scored.csv`, `_MANUAL_CHECK.xlsx` | 30 | v1 scores + manual verification sheet |
| `outputs/stats/bootstrap_*.csv` | 31 | 95% CIs |
| `outputs/language/*` | 32 | rater sheets, κ, detector confusion |
| `outputs/stats/cost_latency.csv` | 33 | calls, tokens, latency, cost |
| `outputs/stats/repeat_runs_E*.csv` | 34 | variance across runs |
| `data/derived/corpus_large.json`, `_report.md` | 40 | large corpus |
| `data/derived/gold_labeling_sheet.xlsx` → `gold_large.csv` | 41 → 42 | multi-gold labels |
| `data/heldout/blank_sheets/*.xlsx`, `sheet_orders.json` | 50 | student workbooks |
| `data/heldout/heldout_queries.csv`, `review_flags.csv`, `excluded_rows.csv` | 51 | held-out queries |
| `outputs/stats/annotator_pairwise.csv`, `lexicon_coverage_heldout.csv` | 52 | R11 / R1 coverage |

## 4. Schemas
- **knowledge_base.json**: list of `{chunk_id, title, text}`; large corpus adds `origin` (`original_21`/`prospectus`), `source_pages`.
- **queries.csv / heldout_queries.csv**: `query_id, qid, variant, query, gold_chunk_id, gold_answer, category, expected_reply_language` (+ `annotator_id` for held-out). Held-out `query_id` = `Q07_RU_SHORT_S3`.
- **gold_large.csv**: `qid, gold_ids` (pipe-separated, ≥ 1).
- **Generation JSONL record**: `key, query_id, run_id, prompt_sha256, context_ids, model, params, time_utc, experiment, system, output, latency_s, usage{prompt_tokens, completion_tokens, total_tokens, queue_time, prompt_time, completion_time, total_time}, model_returned, request_id, attempts, error`. No API key is ever stored.
