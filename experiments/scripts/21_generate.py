"""Answer generation with the paper's prompt and model (R4 C-alone, R5 Oracle, R7 E x5, R2/R1 A and E).
DRY RUN by default; add --execute to call the Groq API.

  python scripts/21_generate.py --system E --run-id 1                  # plan only
  python scripts/21_generate.py --system E --run-id 1 --execute        # clean E run 1 (resolves I-1)
  python scripts/21_generate.py --system C --run-id 1 --execute        # R4
  python scripts/21_generate.py --system ORACLE --run-id 1 --execute   # R5 (gold passage only)
  python scripts/21_generate.py --system A --corpus large --run-id 1 --execute

Contexts: top-3 of bge-m3 view <system> from outputs/retrieval/<corpus>__<queryset>[__replication]/rankings.csv.
For corpus=small & queryset=original the replication rankings (Chroma backend) are used and the E top-3
is cross-checked against the paper's fixed_results.csv; any mismatch stops the run.
Every run gets its own cache file; runs never share outputs; the original Drive caches are never read."""
import argparse
import pandas as pd
from _common import ROOT, CFG, P, require, log_run
from rsr.io_utils import load_kb, load_queries, doc_text
from rsr.pipeline import contexts
from rsr.prompts_v1 import PROMPT
from rsr.llm import GroqLLM, JsonlCache, run_items

ap = argparse.ArgumentParser()
ap.add_argument("--system", choices=["A", "B", "C", "D", "E", "ORACLE"], required=True)
ap.add_argument("--run-id", type=int, required=True)
ap.add_argument("--corpus", choices=["small", "large"], default="small")
ap.add_argument("--queryset", choices=["original", "heldout"], default="original")
ap.add_argument("--retriever", default="bge-m3")
ap.add_argument("--execute", action="store_true")
ap.add_argument("--allow-mismatch", action="store_true", help="do not stop if E contexts differ from the paper")
a = ap.parse_args()
F = CFG["frozen_method"]

kb_path = P("kb_small") if a.corpus == "small" else P("kb_large")
q_path = P("queries") if a.queryset == "original" else P("heldout_queries")
require(kb_path, q_path)
kb = load_kb(kb_path); id2 = {c["chunk_id"]: c for c in kb}
q = load_queries(q_path, kb_ids=list(id2))
tag = "__replication" if (a.corpus == "small" and a.queryset == "original") else ""
rdir = ROOT / "outputs/retrieval" / f"{a.corpus}__{a.queryset}{tag}"

items = []
if a.system == "ORACLE":
    if a.corpus != "small":
        raise SystemExit("ORACLE is defined on the 21-passage corpus (single gold passage).")
    for r in q.itertuples():
        g = r.gold_chunk_id.split("|")[0]
        items.append({"query_id": r.query_id, "context_ids": [g],
                      "prompt": PROMPT.format(context=doc_text(id2[g]), question=r.query)})
else:
    require(rdir / "rankings.csv")
    rk = pd.read_csv(rdir / "rankings.csv", dtype=str)
    rk = rk[(rk.retriever == a.retriever) & (rk.view == a.system)].set_index("query_id").ranking
    for r in q.itertuples():
        ids, ctx = contexts(rk[r.query_id], id2, F["top_k"])
        items.append({"query_id": r.query_id, "context_ids": ids,
                      "prompt": PROMPT.format(context=ctx, question=r.query)})
    if a.system in ("A", "E") and tag:   # integrity cross-check against the paper's run
        f = P("original_outputs") / ("fixed_results.csv" if a.system == "E" else "baseline_results.csv")
        if f.exists():
            o = pd.read_csv(f, dtype=str).set_index("query_id")
            col = "retrieved_E" if a.system == "E" else "retrieved"
            mism = [it["query_id"] for it in items if "|".join(it["context_ids"]) != o.loc[it["query_id"], col]]
            print(f"context cross-check vs paper ({f.name}:{col}): {len(items) - len(mism)}/{len(items)} identical")
            if mism and not a.allow_mismatch:
                raise SystemExit(f"STOP: {len(mism)} contexts differ from the paper's run, e.g. {mism[:5]}")
        else:
            print(f"WARNING: {f.name} not found; cannot cross-check contexts against the paper")

outdir = ROOT / "outputs/generation" / f"{a.corpus}__{a.queryset}"
cache_path = outdir / f"{a.system}_run{a.run_id}.jsonl"
if not a.execute:
    n_cached = 0
    if cache_path.exists():
        c = JsonlCache(cache_path)
        n_cached = sum(1 for _ in c.rec)
    est = (len(items) - n_cached) * (F["rate_limit_pause_s"] + 1.5) / 60
    print(f"DRY RUN: system={a.system} run={a.run_id} corpus={a.corpus} queryset={a.queryset}")
    print(f"  items={len(items)}  already in this run's cache={n_cached}  new API calls={len(items) - n_cached}")
    print(f"  estimated time (free tier, excl. rate-limit waits) ~{est:.0f} min; output {cache_path}")
    print("Example prompt:\n" + items[0]["prompt"][:800]); raise SystemExit(0)

llm = GroqLLM(F["llm_model"], **F["llm_params"], pause_s=F["rate_limit_pause_s"], max_retries=F["max_retries"])
recs = run_items(llm, JsonlCache(cache_path), items, a.run_id,
                 {"experiment": f"{a.corpus}__{a.queryset}", "system": a.system})
meta = q.set_index("query_id")
rows = [{"query_id": r["query_id"], "qid": meta.loc[r["query_id"], "qid"], "variant": meta.loc[r["query_id"], "variant"],
         "query": meta.loc[r["query_id"], "query"], "expected_reply_language": meta.loc[r["query_id"], "expected_reply_language"],
         "system": a.system, "run_id": a.run_id, "context_ids": "|".join(r["context_ids"] or []),
         "answer": r["output"], "latency_s": r["latency_s"], **{f"usage_{k}": v for k, v in r["usage"].items()},
         "model_returned": r["model_returned"], "time_utc": r["time_utc"]} for r in recs]
pd.DataFrame(rows).to_csv(outdir / f"{a.system}_run{a.run_id}.csv", index=False)
log_run(outdir, __file__, a)
print("ERROR answers:", sum(r["output"] == "ERROR" for r in recs))
