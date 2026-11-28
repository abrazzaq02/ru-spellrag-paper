# PROJECT READY REPORT — RU-SpellRAG v2 (Phase 0 preparation)
Date: 2026-11-27 · Status: **code ready, blocked on your uploads** · No API experiments started · No results fabricated · Original notebooks and data untouched

## 1. What was inspected
| Item | Result |
|---|---|
| Input data | **Not yet added.** `knowledge_base.json`, `queries.csv`, the Drive caches and the evaluation files could not be verified. Validators are ready and will run the moment they arrive (`01_validate_inputs.py` currently reports 11 missing inputs, as expected). |
| Notebooks (GitHub @ `5118955`) | Copied unchanged to `original/` (checksums in DATA_MANIFEST). Prompt, lexicon, checker and detector extracted **verbatim by script** and regression-tested against strings in the notebooks' saved outputs. |
| Lexicon | 120 canonical forms / 175 variants (= paper). Frozen as RU-Norm v1 on 2026-11-27. |
| Cached answers | Analysed from the notebook logs (see §3); the cache files themselves are still needed. |
| Evaluation code | Checker reproduces notebook-visible decisions. **New finding I-10:** a curly-apostrophe "I don’t know." is not counted as an abstention (affects only the "Don't know" count in Table IV, not accuracy). |

## 2. Project layout (`ru_spellrag_v2/`)
```
PROJECT_READY.md  DATA_MANIFEST.md  EXPERIMENT_TRACKER.md  COLAB_SETUP_GUIDE.md  STUDENT_COLLECTION_GUIDE.md
config/        config.yaml (all parameters), paper_reported_values.yaml (printed numbers, for checking)
original/      baseline_rag.ipynb, fix_rag.ipynb                 (read-only copies)
src/rsr/       ru_norm_v1 · prompts_v1 · checker_v1 · langdetect_v1   (FROZEN, verbatim)
               io_utils · retrieval · pipeline · llm · eval_utils · stats · student_text
scripts/       00 env · 01 validate · 02 E-cache audit · 03 replication check · 05 reproduce paper
               10 retrieval (bge-m3/e5/BM25/reranker) · 20 translate · 21 generate (A/C/E/ORACLE)
               30 score · 31 bootstrap · 32 language · 33 cost/latency · 34 repeat-run variance
               40 build corpus · 41 gold candidates · 42 ingest gold · 50 student sheets · 51 ingest · 52 agreement
notebooks/     colab_runner.ipynb
student/       consent_form.md, RU-SpellRAG_collection_TEMPLATE.xlsx
tests/         test_frozen_v1.py, test_stats_and_pipeline.py (10 unit tests), smoke_test_local.py (19 script runs)
data/          original/ 🔒  original_outputs/ 🔒  prospectus/  heldout/raw/  derived/
outputs/       retrieval/ generation/ translations/ stats/ language/ audit/ logs/
docs/          Step-1 audit files
```
**Tests run here:** 10/10 unit tests pass; the end-to-end smoke test runs all 19 local script steps successfully on a clearly labelled **synthetic** fixture in a temporary folder that is deleted afterwards. GPU/API scripts (10, 20, 21) were syntax-checked, and 20/21 were tested in dry-run mode only. They cannot run here (no GPU, no network).

## 3. The 196 cached E answers (finding I-1)
**What the notebook shows.** In `fix_rag.ipynb` cell 12 the log says `answers_fixed: 196 already done, 24 to go`, and the progress lines are `10/24 Q52_RU_STD` and `20/24 Q54_CM`. With the 220 queries in order, these two positions match the 24 missing items being exactly **Q50_EN … Q55_CM**. The earlier session therefore stopped after Q49_CM, which is consistent with an ordinary Colab disconnect and resume.

**Why it is still a risk.** The original `run_cached()` keys the cache by `query_id` only. It does not store the prompt or the retrieved passages. If anything that affects E's context changed between the two sessions (a lexicon edit, translations, RRF, top-k), the 196 old answers would have been silently reused with outdated contexts. The saved files cannot prove this either way.

**How we resolve it without contamination.**
1. *Stage 1 (no API, `02_audit_e_cache.py`)*: confirm that `answers_fixed.csv` has 220 rows and that its last 24 rows are Q50–Q55 (generation order), and that `fixed_results.csv:answer_E` equals the cache file. Also check in Google Drive (right-click → *File information → Activity*) and in Colab (*File → Revision history*) whether the RU-Norm cell or the E code changed between the two sessions. Record what you find in `outputs/audit/e_cache_audit.md`.
2. *Clean regeneration (`21_generate.py --system E --run-id 1..5`)*: new cache per run, keyed by **sha256(model + parameters + run id + full prompt incl. context)**. The old Drive caches are never read. Before any call, the script checks that every E top-3 context equals `fixed_results.csv:retrieved_E` and stops on any mismatch.
3. *Stage 2 (`02_audit_e_cache.py` after ≥ 2 clean runs)*: compare the original 196 answers with the clean runs, and compare clean runs with each other. **Decision rule, fixed now:** if original-vs-clean correctness agreement is below the clean-vs-clean minimum, the clean runs become the primary E result and the paper says so. Otherwise, the paper reports no evidence of contamination and gives the five-run mean ± SD alongside the original single-run numbers.

## 4. Decisions applied
| Decision | Implemented as |
|---|---|
| Oracle = gold passage directly | `--system ORACLE`: context = the gold passage only (one passage), same prompt |
| E = 5 independent runs | runs 1–5, separate cache files. Translations are **frozen** (the paper's translations.csv), so retrieval equals the paper's E and the variance measured is generation variance. (`config.yaml: translations: per_run` would also re-translate: +220 calls per run.) |
| Students write RU_SHORT + CM | 2 columns per question; `config.yaml heldout.forms` |
| Groq free tier | 3 s pause (as in the paper), Retry-After back-off, resumable per-run caches, dry-run default |
| Prospectus will be provided | `40_build_corpus.py` keeps the 21 passages and adds prospectus chunks; multi-gold labelling sheet |

## 5. Blockers
1. ⬜ `knowledge_base.json` — blocks everything except student-sheet design.
2. ⬜ `queries.csv` — blocks everything (student sheets need the 55 English questions).
3. ⬜ Drive folder `ru_spellrag/` (especially `translations.csv`, `fixed_results.csv`, `answers_fixed.csv`, `ablation_retrieval.csv`, `baseline_results.csv`).
4. ⬜ Your manual labels and any McNemar or Table V sheets.
5. ⬜ Prospectus PDF + typed image tables (R2).
6. ⬜ Ethics/approval check, consent-form blanks, 3–5 students, 2 language raters.
7. ⬜ Colab: `GROQ_API_KEY` secret, T4 runtime.

## 6. Files to add (into `data/…`, see DATA_MANIFEST.md)
1. `knowledge_base.json`
2. `queries.csv`
3. From `MyDrive/ru_spellrag/`: `translations.csv`, `answers_fixed.csv`, `fixed_results.csv`, `baseline_results.csv`, `ablation_retrieval.csv`, `answers.csv`, `judge.csv`, `baseline_answers.csv`, `manual_check_fixed.csv`
4. Your filled manual-label files (baseline and E) and any analysis spreadsheet
5. (for R2, can come later) the prospectus PDF and the hand-typed table texts

## 7. First experiment to execute
**Before any API call (no cost):** with items 1–3 in place, run `01`, `05`, `02 (stage 1)` and `31 --source original` locally, then run cell 1 in Colab: retrieval replication `10_retrieval.py --backend chroma --tag replication` + `03_replicate_retrieval.py` (0 API calls, about 5 min on T4).
**First API experiment:** `python scripts/21_generate.py --system E --run-id 1` (dry run), then `--execute`. That is 220 Groq calls, about 15–20 min on the free tier. It is the clean regeneration of E, resolves I-1, and is run 1 of the five E runs.
