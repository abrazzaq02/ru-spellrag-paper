# EXPERIMENT TRACKER — RU-SpellRAG revision
Status key: ✅ completed · 🟡 partially completed · ❌ missing · ⛔ impossible with current resources
Last updated: 2026-11-27 (audit; **no new experiments run yet**)

| # | Recommendation | Status | Depends on | Human? | API calls (est.) | Priority |
|---|---|---|---|---|---|---|
| R1 | Held-out RU-Norm evaluation | ❌ | lexicon freeze, students | **Yes** | ~1,000–1,300 | P4 (collection starts P0) |
| R2 | 150–300 chunk corpus | ❌ | full prospectus text, multi-gold labels | Yes (labelling) | ~660 | P3 |
| R3 | BM25, multilingual-e5, bge-reranker-v2-m3 | ❌ | KB, GPU | No | 0 (retrieval only; reuses translations) | P2 |
| R4 | C-alone answer generation | ❌ | translations.csv | No | 220 | P1 |
| R5 | Oracle (gold passage) generation | ❌ | KB | No | 220 | P1 |
| R6 | Bootstrap 95% CIs | ❌ | existing per-query CSVs | No | 0 | P0 |
| R7 | 3–5 repeated runs of E | ❌ | fixed cache code | No | 660–1,100 | P1 |
| R8 | Improved language evaluation | 🟡 | answers A/E (+ new runs) | **Yes** | 0 | P0–P1 |
| R9 | Cost & latency measurement | 🟡 | instrumented code | No | piggybacks on R4/R5/R7 | P1 |
| R10 | Pipeline figure + qualitative examples | 🟡 | existing outputs | No | 0 | P0 |
| R11 | Annotator agreement | ❌ | R1 data | **Yes** | 0 | P4 |

---

## R1 — Held-out evaluation of RU-Norm
- **Current state:** Lexicon (175 variants) was written with knowledge of the test queries; leakage visible (e.g. `umra`, `chnda`, `hrtal`, `srgrmi`). Paper lists this as a limitation.
- **Exact work (proposed):**
  1. Freeze RU-Norm: commit the `CANON` dict as `ru_norm_v1.py`, record its SHA-256 and the date, *before* collection.
  2. Give 3–5 students the 55 **English** questions only (randomised order); each writes RU_SHORT and CM (optionally RU_STD) as they would type to a chatbot. No access to existing queries/lexicon.
  3. Store as `heldout_queries.csv` (`query_id, annotator_id, variant, query, qid, gold_chunk_id, gold_answer`).
  4. Report: OOV rate of new tokens vs lexicon (lexicon coverage), and A / B / C / D / E retrieval + A / E answers on held-out queries, per annotator and pooled.
  5. Paired test held-out vs original, cluster bootstrap by question.
- **Not allowed:** editing the lexicon after seeing held-out queries (unless reported as a separate "v2" condition).

## R2 — Larger retrieval corpus (150–300 chunks)
- **Current state:** 21 passages, one per topic → retrieval is unusually easy.
- **Exact work:** take the full prospectus (all sections, not just student policy); chunk to ~150–300 passages (fixed rule, e.g. ~120–200 words with section titles); **keep the original 21 passages in the index**; label every chunk that contains each gold answer (multi-gold); rerun A–E and R3 baselines; generate answers for A, E (and C if R4 shows it is competitive). Metrics with multi-gold: Hit@1 = any gold at rank 1; Recall@k; MRR@10; add nDCG@10.
- **Needed from you:** full prospectus PDF / text, permission to use it.
- **Keep:** the 21-passage results stay in the paper as the controlled setting; the large corpus is an *added* setting.

## R3 — Additional retrieval baselines
- **Exact work:** on both corpora, for views A, B, C (and RRF E):
  - **BM25** (`rank_bm25`, Okapi, default k1=1.5, b=0.75; same lowercase tokeniser as RU-Norm).
  - **multilingual-e5-large** (`intfloat/multilingual-e5-large`; prefixes `query: ` / `passage: `).
  - **bge-reranker-v2-m3** cross-encoder reranking the top-20 of A and of E (A+rerank, E+rerank).
  - Retrieval metrics only; answer generation only for the best 1–2 new configurations.
- **Resources:** free Colab T4.

## R4 — C-alone answer generation
- **Current state:** paper explicitly says this is "a direct next step".
- **Exact work:** contexts = top-3 of view C (already computed); same prompt/model; reuse cached translations; 220 calls; key-fact checker + manual verification; compare with A and E (McNemar + CI).

## R5 — Oracle retrieval
- **Exact work:** context = gold passage (+ 2 fixed non-gold passages, e.g. the next-ranked non-gold from A, so context length matches top-3) — *decide variant: gold-only vs gold+2 distractors; recommend reporting gold+2 as primary, gold-only optional.* 220 calls. Gives the generation upper bound and quantifies the "bottleneck moved to generation" claim.

## R6 — Bootstrap 95% confidence intervals
- **Exact work:** **cluster (question-level) bootstrap**: resample the 55 questions with replacement (all 4 forms together), 10,000 resamples, percentile CIs, fixed seed. For Hit@1, Recall@3, MRR, accuracy per form & overall, SCS, and paired differences (E−A). Can be run in this workspace with numpy once `fixed_results.csv` + `ablation_retrieval.csv` are uploaded.

## R7 — Repeated runs of E (3–5)
- **Current state:** one run; 196/220 answers from an older cache (audit finding I-1).
- **Exact work:** change cache key to `(run_id, system, query_id, hash(prompt))`; store prompt hash, context IDs, model string, timestamp, token usage. Run E 5× (run 1 = clean regeneration). Also re-run A 3× if budget allows, so variance is known for both. Report mean ± SD across runs, per-query flip rate, and Fleiss' κ / % agreement of correctness across runs.

## R8 — Improved language evaluation
- **Current state:** word-list detector (≥12% Urdu function words); fails on short neutral replies ("30 marks.", "Rs. 53,500."); claim about 13 English→Roman Urdu replies unverified.
- **Exact work:** manual labels for all A and E replies with categories `English / Roman Urdu / mixed / Urdu-script present / language-neutral (numbers/names only)`; second rater on all or ≥ 50% → Cohen's κ; report detector precision/recall vs manual; compute language accuracy **excluding neutral replies**. Optional separate condition: a revised prompt that addresses the EN→RU replies (documented as a new condition; original prompt results kept).

## R9 — Cost and latency
- **Exact work:** time each stage with `time.perf_counter()` excluding the rate-limit pause: normalisation, embeddings per view, RRF, translation call, generation call; log Groq `usage` tokens; report median / p90 latency and tokens per query for A, B, C, E (+ reranker); cost = tokens × current published price (record date and source).

## R10 — Pipeline figure + qualitative examples
- **Exact work:** vector diagram of A/B/C views → bge-m3 → rankings → RRF → top-3 → gpt-oss-20b; table of 4–6 real examples (query → A top-1 → E top-1 → answers), selected from existing outputs only (e.g. Q49_RU_SHORT transport fee, Q43_RU_STD "bees din", Q02_RU_SHORT). Draft can start now.

## R11 — Annotator agreement for new queries
- **Exact work:** for each pair of students: token-level spelling agreement (exact-match rate for aligned words), mean normalised edit distance, Jaccard of spelling variants, and per-annotator lexicon OOV rate; Krippendorff's α / Cohen's κ for the human correctness and language labels (R8). Note: there is no "right" spelling, so report *variation*, not error.
