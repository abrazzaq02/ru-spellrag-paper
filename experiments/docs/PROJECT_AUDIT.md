# PROJECT AUDIT — RU-SpellRAG
**Paper:** *Same Question, Different Spelling: Robustness of Retrieval-Augmented Generation to Roman Urdu Spelling Variation* (Soomro, Ahmed, Razaque, Ali — Dept. of AI, Aror University, Sukkur)
**Audit date:** 2026-11-27 · **Step:** 1 of N (audit only — no experiments run, no files of yours modified)

> **Integrity note.** Every number below marked ✅ was read directly from the paper PDF or from the saved outputs inside your notebooks. Nothing has been re-run. Items marked ⚠️ are findings that need your attention. Proposed work is labelled *proposed*, never as a result.

---

## 0. What was actually available to inspect

| Source | Status |
|---|---|
| Paper PDF | ✅ Read in full (8 sections, 5 tables, 1 figure, 11 references) |
| GitHub `Hassnain615/robustness-of-rag` (public, commit `5118955`, 2026-11-22) | ✅ Cloned. Contains **only two files**: `baseline_rag.ipynb`, `fix_rag.ipynb` (both with saved outputs) |
| Hugging Face `Hassnain615/Queries` | ⚠️ Page metadata read via web (220 rows, 9 columns, no dataset card, no license). The CSV itself **could not be downloaded** — this workspace's network blocks huggingface.co |
| `knowledge_base.json` (21 passages) | ❌ **Not in the repo, not on HF, not in the project folder** |
| Google Drive cache folder `ru_spellrag/` (all intermediate CSVs, charts, manual check sheet) | ❌ Not available — lives in your Google Drive |
| Manual correctness labels, McNemar / error-analysis scripts | ❌ Not found anywhere |
| LaTeX / Word source of the paper | ❌ Not available (only the PDF) |
| BibTeX file | ❌ Not available (references only as typeset text in PDF) |

No API keys or credentials were found in either notebook (they read `GROQ_API_KEY` from Colab Secrets — good practice).

---

## A. Research understanding

**Problem.** University RAG chatbots in Pakistan receive questions in Roman Urdu, which has no fixed spelling (`kitni / ktni / kitny`). Does a RAG assistant give the same correct answer when only the spelling of a question changes?

**Research questions (as stated in paper).**
- **RQ1** — How much does retrieval quality drop across Roman Urdu spellings?
- **RQ2** — Does the final answer change, and is it in the right language?
- **RQ3** — Can a training-free retrieval-side fix reduce the drop?

**Implicit hypotheses** (not stated formally in the paper — worth adding): H1 retrieval degrades monotonically from EN → CM → RU_STD → RU_SHORT; H2 most answer errors originate in retrieval; H3 normalization + translation views fused by RRF recover most of the loss without changing models.

**Dataset (RU-SpellRAG).** 55 questions × 4 forms = 220 queries over 21 hand-made English passages from the Aror prospectus (student policy pages; image tables typed by hand). One gold passage per question. Forms: `EN`, `RU_STD`, `RU_SHORT` (chat-style, vowels dropped), `CM` (code-mixed). All queries written by **one annotator**. 10 categories (fees = 15 questions, grading = 3).

**Fixed pipeline (verified in code).**
- Embedding: `BAAI/bge-m3`, normalized, documents embedded as `"{title}. {text}"`.
- Vector store: ChromaDB in-memory, cosine HNSW. Top-k = 3.
- LLM: `openai/gpt-oss-20b` via **Groq API**, `temperature=0`, `reasoning_effort="low"`, `max_tokens=800`, 3 s pause between calls.
- Prompt: answer only from context, say "don't know" otherwise, reply in the question's language/script, 1–2 sentences.

**Systems A–E (retrieval views).**
| ID | Definition | LLM calls added |
|---|---|---|
| A | Original query (baseline) | 0 |
| B | RU-Norm normalized query | 0 |
| C | LLM English translation of query (same gpt-oss-20b) | +1 / query |
| D | RRF(A, B) | 0 |
| E | RRF(A, B, C) — **full system**; only system with generated answers | +1 / query |

**RU-Norm.** Lowercase → collapse ≥3 repeated letters → tokenise → dictionary lookup of 175 chat-spelling variants mapping to 120 canonical forms (verified: 175 unique variants, no variant maps to two forms).

**RRF.** `score(d) = Σ_v 1/(60 + rank_v(d))` over full rankings of all 21 passages.

**Evaluation.** Hit@1, Recall@3, MRR@3; answer accuracy via a deterministic regex key-fact checker (55 question patterns + 2 forbidden patterns + abstention regex), manually verified; Spelling Consistency Score (SCS = % questions correct in all 4 forms); retrieval consistency; reply language by Urdu-function-word ratio ≥ 12%. An LLM judge (same model) was run and then rejected.

---

## B. Existing experiments

| # | Experiment | Where | Data | Metrics | Result (as saved) | Reproducible from released material? |
|---|---|---|---|---|---|---|
| E1 | Baseline retrieval (A) | baseline nb, cell 6 | 220 q / 21 chunks | Hit@1, R@3, MRR | EN .964/1.0/.982 · RU_STD .745/.982/.858 · RU_SHORT .618/.818/.703 · CM .873/.982/.921 ✅ = Table II | **No** — KB missing. Yes if KB released (deterministic up to float noise) |
| E2 | Baseline generation | baseline nb, cell 8 | 220 | — | 220 answers, 0 errors | No (KB missing; LLM API non-deterministic) |
| E3 | LLM-judge accuracy | baseline nb, cell 10–12 | 220 | acc, SCS | 94.5/83.6/70.9/85.5; judge SCS 58.2% ✅ matches §V-B | Partly (needs E2 outputs) |
| E4 | Reply-language check | both nbs | 220 | lang_ok | A: 76.4/85.5/87.3/81.8 ✅ = Table II | Yes given answers |
| E5 | Retrieval ablation A–E | fix nb, cell 10 | 220 | Hit@1, R@3, MRR | ✅ matches Table III exactly | No (KB missing) |
| E6 | Translations for view C | fix nb, cell 8 | 220 | — | loaded from cache (220 done) | Cache in Drive only |
| E7 | Full-system (E) generation | fix nb, cell 12 | 220 | — | ⚠️ **196 loaded from earlier cache, 24 generated** | See ⚠️ I-1 |
| E8 | Key-fact checker A vs E | fix nb, cell 14 | 220 | acc, abstain, SCS | A 90.9% → E 95.5%; SCS 67.3% → 83.6% ✅ = abstract/Table IV | Yes given answers |
| E9 | Manual verification of A and E labels | not in repo | 440 | agreement | "checker matched manual labels on all 220 baseline answers" | ❌ labels not released |
| E10 | Exact McNemar tests | not in repo | paired | p | 13/3 → p=.021; 11/0 → p<.001; 9/0 → p=.004; 9/2 → p=.065 | ❌ no code — **p-values re-checked from the stated counts: correct** |
| E11 | Error taxonomy (Table V), accuracy | Hit@1 (96.0% / 70.5%), per-category Hit@1 (conduct 33%, refund 50%), retrieval consistency E (63.6%) | not in repo | — | — | ❌ no code |

**Cross-check of paper vs notebook outputs:** all numbers in Tables II, III, IV and Fig. 1 match the saved outputs. The 10 remaining E errors listed in the notebook agree with the paper's claim "7 of 10 had gold at rank 1; 3 queries lack gold in top 3" (Q22_RU_STD, Q22_RU_SHORT, Q51_RU_SHORT). The 16 judge-vs-manual disagreements reconcile (184 vs 200 correct).

**Missing experimental outputs** (exist only in your Drive or nowhere): `answers.csv`, `judge.csv`, `translations.csv`, `answers_fixed.csv`, `baseline_results.csv`, `fixed_results.csv`, `ablation_retrieval.csv`, `manual_check_fixed.csv` (+ your filled-in labels), charts, the knowledge base, and scripts for E9–E11.

---

## C. Research gaps — mapping of the 11 recommendations

Summary (details and exact work in `EXPERIMENT_TRACKER.md`):

| # | Recommendation | Status | Blocker |
|---|---|---|---|
| R1 | Held-out RU-Norm evaluation | **Missing** | Needs 3–5 students (human) |
| R2 | 150–300 chunk corpus | **Missing** | Needs full prospectus text + new gold labelling |
| R3 | BM25 / multilingual-e5 / bge-reranker-v2-m3 | **Missing** | GPU (free Colab OK) |
| R4 | C-alone answer generation | **Missing** (paper names it as next step) | 220 API calls; translations reusable |
| R5 | Oracle retrieval | **Missing** | 220 API calls |
| R6 | Bootstrap 95% CIs | **Missing** — computable from existing per-query CSVs | Need your Drive CSVs |
| R7 | 3–5 repeated runs of E | **Missing** (single run; partly cached) | 660–1100 API calls; cache code must change |
| R8 | Better language evaluation | **Partially done** (word-list detector, limitation acknowledged) | Manual labels (human) |
| R9 | Cost & latency | **Partially done** (qualitative only: "roughly doubled API calls") | Instrumentation needed |
| R10 | Pipeline figure + qualitative examples | **Partially done** (examples exist in notebook outputs/text; no figure) | None — can be done now |
| R11 | Annotator agreement | **Missing** (depends on R1) | Human annotators |

Nothing is *impossible* with current resources; R1, R8, R11 are **blocked on human participation**, and R2 on source material.

---

## D. Technical audit

**Can the code run?**
- **On a machine without GPU/network: No.** No GPU, `chromadb`/`sentence-transformers`/`groq`/`torch`/`rank_bm25` not installed and package installs are blocked (network off), Hugging Face and the Groq API are unreachable, and the knowledge base is missing. *Therefore Step 2 experiments will have to be run by you in Colab (or anywhere with GPU + Groq access); I can write the code and analyse the outputs you upload.* Pure-statistics work (bootstrap, McNemar, agreement) **can** run here once you upload the CSVs.
- **In Colab: very likely yes**, as designed: T4 GPU, `GROQ_API_KEY` in Secrets, `knowledge_base.json` + `queries.csv` uploaded, Drive mounted.

**Dependencies & configuration problems.**
1. `pip install chromadb sentence-transformers groq` is **unpinned** — future versions may change behaviour. Pin versions and log `pip freeze` with every run.
2. Colab-only APIs (`google.colab.drive`, `userdata`) and hard-coded `device="cuda"` — fail outside Colab. Make these configurable.
3. Groq model `openai/gpt-oss-20b` is a hosted model that can be updated or retired; record run dates and the model string returned by the API.
4. `run_cached()` keys the cache **only by `query_id`** — it does not store the prompt, context, model or run index. Consequences: (a) re-running with a changed context silently returns old answers; (b) repeated runs (R7) would just reload run 1. Must be fixed before any new generation.
5. Latency is not measured, and `time.sleep(PAUSE)` sits inside `chat()`, so naive timing would include the 3 s pause.
6. No random seeds/versions logged; no config file; results only in Drive.

**Reusable assets** (once you provide the Drive CSVs): translations (view C — reusable for R4 and for the larger corpus), baseline answers, retrieval ablation, key-fact checker, manual check sheet, RU-Norm code. The 21-passage KB will be a subset of the R2 corpus.

---

## E. Research-integrity findings (⚠️ please read)

| ID | Finding | Risk | Recommended action |
|---|---|---|---|
| **I-1** | E answers: notebook shows **196 of 220 loaded from an earlier cache**, 24 newly generated. Because the cache is keyed only by `query_id`, we cannot confirm from the notebook that all 196 were generated with the *final* E contexts (final lexicon, final RRF). | Medium–High: headline E numbers rest on this | Check Drive history of `answers_fixed.csv`, or regenerate E cleanly (this also becomes repeated run #1 for R7). Report honestly if numbers move. |
| **I-2** | Paper numbers with **no released code**: manual labels, McNemar tests, Table V, conditional accuracy (96.0/70.5%), per-category Hit@1, E retrieval consistency 63.6%, "12 fixed / 3 broken" SCS. | Medium (reproducibility) | Add a `analysis.ipynb` that recomputes all of them from saved CSVs. (McNemar values already verified correct from counts.) |
| **I-3** | Paper says "We release the dataset and code", but `knowledge_base.json` is not released and the HF dataset has no card/license. | Medium | Release KB (if the prospectus licence permits), add dataset card + license. |
| **I-4** | `baseline_rag.ipynb` header says **"Llama-3.1-8B (Groq)"**, but code uses `openai/gpt-oss-20b`. | Low (doc error) | Fix markdown header. Confirm all baseline answers came from gpt-oss-20b. |
| **I-5** | **Lexicon leakage is visible in the code**: entries such as `umra`, `chnda`, `hrtal`, `srgrmi`, `szain`, `rishtydar`, `bhr`, `shehr`, `transprt`, `wja` correspond to words in the test queries. Paper acknowledges optimism; held-out test (R1) is essential. | High for the B/E claims | R1 with a **frozen** lexicon (commit + hash before students write queries). |
| **I-6** | Some RU-Norm mappings are ambiguous with English words: `or→aur`, `me→mein`, `he→hai`, `lie→liye`, `pas→pass`, `b→bhi`, `h→hai`. These also rewrite EN and CM queries. | Low–Medium | Report as an observed property; *proposed* analysis: count how often B changes EN/CM queries. Do not change the lexicon for the original experiments. |
| **I-7** | Key-fact checker patterns are lenient for some questions: the YES pattern matches `ji`, `include`, `shamil` (so "Ji nahi…" could pass a yes-question); NEG matches `not` (a yes-answer containing "not" could pass); Q20 accepts any "1/one/ek"; Q39 accepts two different amounts. | Medium (mitigated by your manual check) | Release manual labels; add a second human rater (Cohen's κ) — fits R8/R11. |
| **I-8** | The claim "the model answered 13 of the 55 English questions in Roman Urdu" is based on the word-list detector only. | Medium | Hand-verify before keeping this sentence (R8). |
| **I-9** | Exactly one gold passage per question. With 150–300 chunks, several chunks may contain the answer. | Will matter for R2 | Multi-gold labelling for the large corpus. |

None of these invalidate the paper; they are what a careful reviewer would ask about, and they are fixable.

---

## Human participation required

1. **3–5 students (R1, R11)** — each rewrites the 55 English questions as they would really type them (at least RU_SHORT and CM; ideally also RU_STD) **without seeing your queries or the lexicon**. ~45–60 min each. Need informed consent, anonymised IDs, and possibly departmental/ethics approval for collecting student-written text.
2. **Second human rater (R8, R7, I-7)** — independently labels answer correctness and reply language for a subset (or all) of answers → Cohen's κ.
3. **You / co-authors (R2)** — supply the full prospectus text (including image tables), split it into chunks, and mark *all* passages that contain each answer (multi-gold).
4. **Manual verification** of every new generated answer set used in the paper (as you did for E).

## Paid API / compute resources

| Resource | Need | Free option? | Estimate (*to be confirmed against current Groq pricing*) |
|---|---|---|---|
| GPU for bge-m3, multilingual-e5-large, bge-reranker-v2-m3 over ≤300 chunks & ~1–2k queries | Yes | **Free Colab T4 is sufficient** | 0 |
| Groq gpt-oss-20b calls | ≈ 3,000–5,000 new calls total (R4 220, R5 220, R7 660–1,100, R2 ≈ 660, R1 ≈ 1,000–1,300 incl. translations) | Free tier works but **rate limits are the bottleneck** (your paper already notes this) | On a paid tier, a few USD in total at ~1–1.5k tokens/call; mainly a time issue on free tier |
| Storage | Drive / GitHub | Free | 0 |

No paid services are strictly required; a paid Groq tier would only speed things up.
