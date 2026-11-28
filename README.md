# Same Question, Different Spelling
**Robustness of Retrieval-Augmented Generation to Roman Urdu Spelling Variation**

Hassnain Soomro, Aqib Ahmed, Abdul Razaque, Liaquat Ali
Department of Artificial Intelligence, Aror University of Art, Architecture, Design and Heritage, Sukkur, Pakistan

## Repository layout
| Folder | What it holds | Status |
|---|---|---|
| [`paper/`](paper/) | **Final paper** (LaTeX, IEEE conference template), built from the verified original results | ready to submit |
| [`experiments/`](experiments/) | Reproducible code for the extended study (`ru_spellrag_v2`): retrieval baselines, repeated runs, oracle, held-out student queries, bootstrap CIs, language and cost evaluation | code ready, not yet run |
| [`drafts/paper_v2_extension/`](drafts/paper_v2_extension/) | Draft of an extended (journal) version with red `PENDING` placeholders for results of the experiments above | waiting for experiment outputs |

## Compile the paper
**Overleaf:** New Project → Import from GitHub (or Upload Project), then set *Main document* to `paper/main.tex` and *Compiler* to pdfLaTeX.
`paper/main_single_file.tex` is the same paper in one file, with the references built in, for pasting into any blank project.

**Locally:** `cd paper && latexmk -pdf main.tex`

## Key results (21-passage corpus, 220 queries)
| | Baseline (A) | Full system (E) |
|---|---|---|
| Accuracy, chat-style Roman Urdu | 76.4% | 89.1% |
| Overall accuracy | 90.9% | 95.5% (McNemar p = 0.021) |
| Spelling Consistency Score | 67.3% | 83.6% |

## Data and original code
- Queries: https://huggingface.co/datasets/Hassnain615/Queries
- Original notebooks: https://github.com/Hassnain615/Robustness-of-RAG (copies in `experiments/original/`)

## Integrity notes
- No result in `paper/` comes from the new experiments; those are listed as limitations and future work.
- One count differs from the first submitted PDF: in Table IV the "don't know" count for E is 1 (EN) and 4 (total), not 0 and 3. The reply to Q07_EN, "I don’t know.", uses a curly apostrophe that the original counting pattern missed. Accuracy is unaffected.
- `experiments/data/original/` and `experiments/data/original_outputs/` are empty: add `knowledge_base.json`, `queries.csv` and the original Drive outputs there before running anything (see `experiments/DATA_MANIFEST.md`).
