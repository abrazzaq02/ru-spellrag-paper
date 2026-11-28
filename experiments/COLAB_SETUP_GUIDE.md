# COLAB SETUP & EXECUTION GUIDE — RU-SpellRAG v2

## 1. What runs where
| Script | Needs | Run **locally** (any laptop) | Run in **Colab (T4 GPU)** |
|---|---|---|---|
| 00 check env | — | ✅ | ✅ |
| 01 validate inputs | pandas | ✅ | ✅ |
| 02 E-cache audit | pandas | ✅ | ✅ |
| 03 retrieval replication check | pandas (after 10) | ✅ | ✅ |
| 05 reproduce paper numbers | pandas, scipy | ✅ | ✅ |
| **10 retrieval (bge-m3, e5, BM25, reranker)** | torch, sentence-transformers, chromadb, rank_bm25; GPU recommended | ⚠️ possible on a CPU laptop (slow, needs ~5 GB of model downloads) | ✅ **recommended** |
| **20 translate** (held-out) | Groq API | ⚠️ any machine with internet + key | ✅ |
| **21 generate** (A, C, E×5, ORACLE, large, held-out) | Groq API | ⚠️ any machine with internet + key | ✅ |
| 30–34 scoring, CIs, language, cost, variance | pandas, scipy, openpyxl | ✅ | ✅ |
| 40–42 large corpus | pdfplumber, openpyxl | ✅ | ✅ |
| 50–52 student sheets, ingest, agreement | openpyxl | ✅ | ✅ |

Local scripts are verified by `tests/smoke_test_local.py`. GPU and API scripts need Colab (T4 GPU) and network access to Groq and Hugging Face. Workflow: run the Colab cells, copy the `outputs/` folder back, then run the scoring and analysis scripts locally.

## 2. One-time setup (≈15 min)
1. Download `ru_spellrag_v2.zip`, unzip, and upload the folder `ru_spellrag_v2/` to **My Drive** (path `MyDrive/ru_spellrag_v2`).
2. Copy your inputs into it (see `DATA_MANIFEST.md` §2):
   - `data/original/knowledge_base.json`, `data/original/queries.csv`
   - the whole Drive folder `MyDrive/ru_spellrag/` → **copy** its files into `ru_spellrag_v2/data/original_outputs/` (copy, do not move; keep the original folder untouched).
3. Groq key: Colab → 🔑 **Secrets** → add `GROQ_API_KEY` → enable *Notebook access*. Never paste the key into a cell or file.
4. Open `notebooks/colab_runner.ipynb` in Colab → Runtime → Change runtime type → **T4 GPU**.
5. Run the first four cells (mount, install, key, env check). `00_check_env.py` must print `COLAB/GPU+API experiments ready : True`.
6. Check your Groq free-tier limits for `openai/gpt-oss-20b` at console.groq.com (Settings → Limits). The scripts pause 3 s between calls (as in the paper), back off on rate-limit errors, and **resume** from the per-run cache, so a stopped run can simply be re-run.

## 3. Dependencies (verified 2026-11-27)
- Colab: `requirements-colab.txt` (sentence-transformers ≥3, chromadb, groq, rank_bm25 0.2.2, pyyaml, openpyxl, pdfplumber). Not pinned to exact versions because this workspace cannot reach PyPI to check them; **every run saves `pip freeze`** in `outputs/logs/env_*.json`. After the first run, copy that freeze into `requirements-colab.txt` and keep it fixed for all remaining runs.
- Local: `requirements-local.txt`. Tested with Python 3.13, pandas 3.0.5, numpy 2.5.3, scipy 1.18.1, openpyxl 3.1.5, pdfplumber 0.11.10 — all local scripts pass.
- Models downloaded from Hugging Face on first use: `BAAI/bge-m3`, `intfloat/multilingual-e5-large`, `BAAI/bge-reranker-v2-m3` (about 2.2 GB each; fine on Colab). A `HF_TOKEN` secret is optional (removes the unauthenticated-download warning seen in your notebooks).
- Reranker: loaded with `sentence_transformers.CrossEncoder`. If this fails for your version, install `FlagEmbedding`; the script interface stays the same.
- Changes vs. the original notebooks (method unchanged): Colab-only calls moved into the runner; device auto-detected; Chroma kept for replication; new experiments use exact cosine search (identical to Chroma at this corpus size; verified in step 1 below).

## 4. Execution order
| # | Cell / command | API calls | Purpose |
|---|---|---|---|
| 1 | `00_check_env.py`, `01_validate_inputs.py` | 0 | inputs present, checksums |
| 2 | `10_retrieval.py --corpus small --queryset original --retrievers bge-m3 --backend chroma --tag replication` then `03_replicate_retrieval.py` | 0 | must reproduce Table III query-by-query |
| 3 | `05_reproduce_paper_numbers.py`, `02_audit_e_cache.py` (stage 1) | 0 | paper numbers from saved files |
| **4** | **`21_generate.py --system E --run-id 1` (dry run) → `--execute`** | **220** | **first API experiment: clean E run 1** |
| 5 | E runs 2–5 | 880 | R7 |
| 6 | `--system C`, `--system ORACLE` | 440 | R4, R5 |
| 7 | `10_retrieval.py … --retrievers bge-m3,e5,bm25 --rerank bge-m3:A,bge-m3:C,bge-m3:E` | 0 | R3 |
| 8 | large corpus: 40/41/42 locally → 10 + 21 (A, E) in Colab | 440 | R2 |
| 9 | held-out: 51/52 locally → 20, 10, 21 (A, E) in Colab | ≈ 1,650 for 5 students | R1 |
| 10 | 30–34 scoring/statistics; manual verification sheets | 0 | R6, R8, R9 |

Estimated wall-clock on the free tier, excluding rate-limit waits: about 15–20 min per 220-call run. The free tier's daily limits are the real constraint, so plan 1–3 runs per day.

## 5. Safety switches built in
- All API scripts are **dry runs unless `--execute`**.
- `21_generate.py` stops if the E (or A) top-3 contexts differ from the paper's `fixed_results.csv` (`--allow-mismatch` overrides; any override must be reported).
- Per-run cache files; a cached answer is reused only if model, parameters, run id and the **exact prompt text (incl. context)** match.
- Scripts refuse to write into `data/original/`, `data/original_outputs/`, `original/`.
- The API key is read from the environment only and never printed or logged.
