"""Compares a replication run of A-E (10_retrieval.py --backend chroma --tag replication)
with the ORIGINAL ablation_retrieval.csv, query by query. Local, no API.
ablation_retrieval.csv has no query_id; rows are 5 blocks (A..E) of 220 in queries.csv order."""
import pandas as pd
from _common import ROOT, P, require

rep_dir = ROOT / "outputs/retrieval/small__original__replication"
orig_f = P("original_outputs") / "ablation_retrieval.csv"
require(orig_f, rep_dir / "metrics_per_query.csv", P("queries"))
q = pd.read_csv(P("queries"), dtype=str)
orig = pd.read_csv(orig_f)
orig["query_id"] = list(q.query_id) * (len(orig) // len(q))
new = pd.read_csv(rep_dir / "metrics_per_query.csv")
new = new[new.config.str.startswith("bge-m3:")].assign(config=lambda d: d.config.str.split(":").str[1])
mrg = orig.merge(new, on=["config", "query_id"], suffixes=("_orig", "_new"))
lines = ["# Retrieval replication vs original ablation_retrieval.csv\n", "| config | rows | hit@1 same | recall@3 same | mrr same |", "|---|---|---|---|---|"]
for c, g in mrg.groupby("config"):
    lines.append(f"| {c} | {len(g)} | {(g['hit@1_orig'] == g['hit@1_new']).mean():.1%} | "
                 f"{(g['recall@3_orig'] == g['recall@3_new']).mean():.1%} | "
                 f"{((g['mrr_orig'] - g['mrr@3']).abs() < 1e-9).mean():.1%} |")
diff = mrg[(mrg["hit@1_orig"] != mrg["hit@1_new"]) | (mrg["recall@3_orig"] != mrg["recall@3_new"])]
lines.append(f"\nRows that differ: {len(diff)}")
if len(diff):
    lines.append(diff[["config", "query_id", "hit@1_orig", "hit@1_new", "recall@3_orig", "recall@3_new"]].to_string(index=False))
(ROOT / "outputs/audit").mkdir(parents=True, exist_ok=True)
(ROOT / "outputs/audit/retrieval_replication.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
