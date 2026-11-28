# PRIORITISED EXECUTION PLAN (proposed — awaiting approval)

**Ground rules:** original paper and original results are kept unchanged; every new experiment is an *added* condition with its own versioned outputs; no number enters the paper unless it comes from a saved output file and (for answers) manual verification.

**Where things run:** GPU and API steps run in Colab; scoring, statistics and paper drafting run locally from the saved output CSVs.

---

### Phase 0 — Collect, freeze, and fix (no new API calls) · ~1 week
| Step | Task | Who | Output |
|---|---|---|---|
| 0.1 | Upload `knowledge_base.json`, `queries.csv`, the whole Drive `ru_spellrag/` folder, your manual labels, and any analysis scripts/spreadsheets | **You** | `project/` folder |
| 0.2 | Resolve I-1 (when was `answers_fixed.csv` generated?) and I-4 (Llama vs gpt-oss header) | research team | note in audit |
| 0.3 | **Freeze RU-Norm v1** (file + SHA-256 + date) | local script | `ru_norm_v1.py` |
| 0.4 | **Start student query collection now** (longest lead time): consent form, instruction sheet, collection sheet with the 55 English questions | team drafts, **you run with 3–5 students** | `heldout_queries.csv` |
| 0.5 | `analysis.ipynb` that recomputes every existing paper number from saved CSVs (incl. McNemar, Table V, conditional accuracy, per-category Hit@1) | local script | reproducibility check |
| 0.6 | **R6** cluster bootstrap CIs on existing results | local script | CI tables |
| 0.7 | **R10** pipeline figure + qualitative examples from existing outputs | local script | figure + table |
| 0.8 | **R8** manual language labelling sheet for A and E (440 replies) | sheet from script 32; **you + 2nd rater label** | labels + κ |

### Phase 1 — Generation experiments on the original 21-passage corpus · ~3–5 days (rate-limited)
| Step | Task | Calls |
|---|---|---|
| 1.1 | Fix `run_cached` (key by run/system/prompt hash; log model, tokens, timing) — **R9 instrumentation** | 0 |
| 1.2 | **R7** E × 5 runs (run 1 = clean regeneration, resolves I-1); A × 3 if budget allows | 1,100 (+660) |
| 1.3 | **R4** C-alone answers | 220 |
| 1.4 | **R5** Oracle answers (gold + 2 fixed distractors; optional gold-only) | 220 (+220) |
| 1.5 | Key-fact checker + **manual verification** of every new answer set (you) | 0 |

### Phase 2 — Retrieval baselines (no LLM calls) · ~1–2 days
| 2.1 | **R3** BM25, multilingual-e5-large, bge-reranker-v2-m3 (top-20 rerank of A and E) on 21 passages, all views | Colab T4 |

### Phase 3 — Larger corpus · ~1–2 weeks (mostly labelling)
| 3.1 | Build 150–300 chunk corpus from full prospectus (original 21 included) | script (code), team (source text) |
| 3.2 | Multi-gold labelling of all 55 questions | **you / co-authors** |
| 3.3 | Rerun A–E + R3 baselines; answers for A, E (+C) ; manual verification | ~660 calls |

### Phase 4 — Held-out evaluation (when student queries are in)
| 4.1 | **R1** evaluate frozen RU-Norm on held-out queries: OOV rate, A–E retrieval, A/E answers | ~1,000–1,300 calls |
| 4.2 | **R11** inter-annotator spelling variation + rater agreement | 0 |

### Phase 5 — Paper revision (Step 3, only after approval)
New versioned manuscript (`paper_v2`), original untouched; new sections: held-out evaluation, large-corpus setting, baselines, oracle/C-alone, variance & CIs, cost/latency, figure, qualitative table, expanded limitations; tracked list of every changed number with its source file.

---

### Critical path
Student collection (0.4) → R1/R11 is the longest chain; that's why it starts in Phase 0. Everything else can proceed in parallel.

### Decisions to make (before Phase 1)
1. Oracle variant: gold + 2 distractors (recommended) and/or gold-only?
2. Number of E repeats: 3 or 5? Also repeat A?
3. Which variants should students write: RU_SHORT + CM only, or also RU_STD?
4. Free Groq tier (slower) or paid tier?
5. Is the full prospectus allowed to be released publicly with the dataset?
