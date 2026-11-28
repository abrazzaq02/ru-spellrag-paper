"""Cost and latency summary (R9). Local, no API. Reads every generation/translation JSONL log and
retrieval timing.json. Cost is computed only if prices are filled in config.yaml (cost:)."""
import json
import pandas as pd
from _common import ROOT, CFG

recs = []
for f in list((ROOT / "outputs/generation").rglob("*.jsonl")) + list((ROOT / "outputs/translations").rglob("*.jsonl")):
    for line in open(f, encoding="utf-8"):
        r = json.loads(line)
        if r.get("output") == "ERROR":
            continue
        recs.append({"file": str(f.relative_to(ROOT)), "system": r.get("system"), "latency_s": r.get("latency_s"),
                     **{k: v for k, v in r.get("usage", {}).items()}})
if not recs:
    raise SystemExit("no LLM logs yet (run 21_generate.py / 20_translate.py with --execute first)")
df = pd.DataFrame(recs)
agg = df.groupby("system").agg(calls=("latency_s", "size"), latency_median_s=("latency_s", "median"),
                               latency_p90_s=("latency_s", lambda x: x.quantile(.9)),
                               prompt_tokens_mean=("prompt_tokens", "mean"), completion_tokens_mean=("completion_tokens", "mean"))
c = CFG["cost"]
if c["price_per_million_input_usd"] is not None and c["price_per_million_output_usd"] is not None:
    agg["usd_per_call"] = (agg.prompt_tokens_mean * c["price_per_million_input_usd"] +
                           agg.completion_tokens_mean * c["price_per_million_output_usd"]) / 1e6
    print(f"prices from: {c['price_source_and_date']}")
else:
    print("cost: prices not set in config.yaml -> reporting tokens only")
print(agg.round(4).to_string())
print("\nPer-query LLM calls by system: A=1 (answer), B=1, C=2 (translate+answer), E=2, ORACLE=1")
for t in (ROOT / "outputs/retrieval").rglob("timing.json"):
    print(f"\nretrieval timing {t.parent.name}:"); print(json.dumps(json.load(open(t)), indent=1)[:1500])
out = ROOT / "outputs/stats/cost_latency.csv"; out.parent.mkdir(parents=True, exist_ok=True); agg.to_csv(out)
