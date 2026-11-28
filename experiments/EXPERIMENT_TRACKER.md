# EXPERIMENT TRACKER — RU-SpellRAG revision (updated 2026-11-27, end of Phase 0 preparation)

**Status key** — `❌ missing` no work · `🛠 code ready` scripts written & tested, not run on real data · `⛔ blocked` waiting for an input/person · `▶ running` · `🟡 partial` · `✅ done` (only with saved outputs + manual verification where answers are involved)
**No experiment has been run on real data. No result below is new.**

| # | Recommendation | Status | Scripts | Blocked on | API calls | Next action |
|---|---|---|---|---|---|---|
| R1 | Held-out RU-Norm evaluation | 🛠 code ready · ⛔ | 50, 51, 52, 20, 10, 21 | queries.csv (to make sheets); **3–5 students** | ≈ 1,650 (5 students) | upload queries.csv → generate sheets → recruit |
| R2 | 150–300 chunk corpus | 🛠 code ready · ⛔ | 40, 41, 42, 10, 21 | **prospectus PDF**, typed image tables, **human multi-gold labels** | 440 (A, E) | upload prospectus |
| R3 | BM25 / multilingual-e5 / bge-reranker-v2-m3 | 🛠 code ready · ⛔ | 10 | KB + queries + translations; Colab GPU | 0 | after replication check |
| R4 | C-alone answers | 🛠 code ready · ⛔ | 21 `--system C`, 30 | KB, queries, translations, replication check | 220 | after E run 1 |
| R5 | Oracle (gold passage only — decision 1) | 🛠 code ready · ⛔ | 21 `--system ORACLE`, 30 | KB, queries | 220 | after E run 1 |
| R6 | Bootstrap 95% CIs | 🛠 code ready · ⛔ | 31 (cluster bootstrap by question, B = 10,000, seed 20261127) | fixed_results.csv, ablation_retrieval.csv | 0 | **can run here as soon as you upload them** |
| R7 | 5 independent E runs (decision 2) | 🛠 code ready · ⛔ | 21 `--system E --run-id 1..5`, 30, 34, 02 | KB, queries, translations, fixed_results.csv | 1,100 | **E run 1 = first API experiment** |
| R8 | Improved language evaluation | 🟡 (v1 detector exists) · 🛠 · ⛔ | 32 (2 raters, κ, neutral class), 30 (Urdu-script flag) | fixed_results.csv; **2 human raters** | 0 | export sheets after upload |
| R9 | Cost & latency | 🟡 (qualitative only in paper) · 🛠 | 21 logs tokens/latency per call; 10 logs retrieval timing; 33 summarises | runs of R4/R5/R7 | 0 extra | automatic with every run; fill prices in config on the run date |
| R10 | Pipeline figure + qualitative examples | 🟡 · ⛔ | (figure drafted in Step 3) | fixed_results.csv for real examples | 0 | after upload |
| R11 | Annotator agreement | 🛠 code ready · ⛔ | 52 (pairwise edit distance, Jaccard, exact match, lexicon coverage); 32 (rater κ) | R1 data | 0 | after collection |

## Integrity items
| ID | Item | Status | Tool |
|---|---|---|---|
| I-1 | 196 cached E answers | 🛠 investigation procedure ready (see PROJECT_READY §3) | 02, 21 |
| I-2 | paper numbers without code | 🛠 05 recomputes 70+ printed values | 05 |
| I-3 | KB not released | ⛔ your decision (licence) | — |
| I-4 | "Llama-3.1-8B" header in baseline notebook | ⛔ fix the markdown in your GitHub copy (code is gpt-oss-20b) | — |
| I-5 | lexicon leakage | 🛠 v1 frozen 2026-11-27 + held-out test | 52, R1 |
| I-7 | lenient checker patterns | 🛠 manual check sheets for every run | 30 |
| I-8 | "13 English→Roman Urdu replies" unverified | 🛠 | 32 |
| **I-10 (new)** | v1 abstention regex misses a curly apostrophe: `I don’t know.` (Q07_EN, system E) is **not** counted as "don't know". Correctness is unaffected; Table IV "Don't know" for E/EN is probably 1, not 0 (total 4, not 3). | 🛠 reported separately as `abstain_v2`; v1 unchanged | 05, 30 |

## Run log (fill in as runs happen)
| Date | Script + args | Calls | Output | Verified by | Notes |
|---|---|---|---|---|---|
| — | — | — | — | — | — |
