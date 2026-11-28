"""English translation view (view C) for NEW query sets (held-out). Uses the paper's TRANSLATE prompt
and model. The original 220 queries reuse the frozen translations.csv from the paper's run.
DRY RUN by default; add --execute to call the Groq API.
  python scripts/20_translate.py --queryset heldout            # plan only
  python scripts/20_translate.py --queryset heldout --execute"""
import argparse
import pandas as pd
from _common import ROOT, CFG, P, require, log_run
from rsr.prompts_v1 import TRANSLATE
from rsr.llm import GroqLLM, JsonlCache, run_items

ap = argparse.ArgumentParser()
ap.add_argument("--queryset", choices=["heldout", "original"], default="heldout")
ap.add_argument("--run-id", type=int, default=1, help="only for --queryset original with per-run translations")
ap.add_argument("--execute", action="store_true")
a = ap.parse_args()
qp = P("heldout_queries") if a.queryset == "heldout" else P("queries")
require(qp)
q = pd.read_csv(qp, dtype=str, keep_default_na=False)
name = "heldout" if a.queryset == "heldout" else f"original_run{a.run_id}"
outdir = ROOT / "outputs/translations"; cache_path = outdir / f"{name}.jsonl"
items = [{"query_id": r.query_id, "prompt": TRANSLATE.format(q=r.query), "context_ids": None} for r in q.itertuples()]
F = CFG["frozen_method"]
if not a.execute:
    cache = JsonlCache(cache_path) if cache_path.exists() else None
    print(f"DRY RUN: {len(items)} translation prompts for {name}; cache file {cache_path} "
          f"({'exists' if cache else 'new'}). Est. time on free tier >= {len(items) * (F['rate_limit_pause_s'] + 1) / 60:.0f} min.")
    print("Example prompt:\n" + items[0]["prompt"]); raise SystemExit(0)
llm = GroqLLM(F["llm_model"], **F["llm_params"], pause_s=F["rate_limit_pause_s"], max_retries=F["max_retries"])
recs = run_items(llm, JsonlCache(cache_path), items, a.run_id, {"experiment": "translate", "system": "C-translation"})
pd.DataFrame([{"query_id": r["query_id"], "translation": r["output"]} for r in recs]).to_csv(outdir / f"{name}.csv", index=False)
log_run(outdir, __file__, a)
