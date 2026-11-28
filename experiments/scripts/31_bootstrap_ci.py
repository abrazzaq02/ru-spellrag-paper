"""Question-level (cluster) bootstrap 95% CIs (R6). Local, no API.
--source original : CIs for the paper's A and E results (fixed_results.csv + ablation_retrieval.csv)
--source scored   : CIs for every *_scored.csv in a generation dir (e.g. the 5 E runs, C, ORACLE)"""
import argparse
import pandas as pd
from _common import ROOT, CFG, P, require
from rsr.stats import cluster_bootstrap, paired_cluster_bootstrap

ap = argparse.ArgumentParser()
ap.add_argument("--source", choices=["original", "scored"], default="original")
ap.add_argument("--dir", default="outputs/generation/small__original")
a = ap.parse_args(); bs = CFG["bootstrap"]; kw = dict(B=bs["B"], seed=bs["seed"], alpha=bs["alpha"])
rows = []
def add(label, df, col, stat="mean"):
    r = cluster_bootstrap(df, col, "qid", stat=stat, **kw); rows.append({"item": label, **r})
if a.source == "original":
    od = P("original_outputs"); require(od / "fixed_results.csv", od / "ablation_retrieval.csv", P("queries"))
    ev = pd.read_csv(od / "fixed_results.csv")
    q = pd.read_csv(P("queries"), dtype=str)
    abl = pd.read_csv(od / "ablation_retrieval.csv"); abl["qid"] = list(q.qid) * (len(abl) // len(q))
    for s in "AE":
        add(f"accuracy {s} ALL", ev, f"correct_{s}"); add(f"SCS {s}", ev, f"correct_{s}", "all")
        add(f"retrieval consistency {s}", ev, f"hit1_{s}", "all")
        for v in ["EN", "RU_STD", "RU_SHORT", "CM"]:
            add(f"accuracy {s} {v}", ev[ev.variant == v], f"correct_{s}")
    for c in "ABCDE":
        for m in ["hit@1", "recall@3", "mrr"]:
            add(f"{m} {c} ALL", abl[abl.config == c], m)
            for v in ["EN", "RU_STD", "RU_SHORT", "CM"]:
                add(f"{m} {c} {v}", abl[(abl.config == c) & (abl.variant == v)], m)
    rows.append({"item": "accuracy E-A ALL (paired)", **paired_cluster_bootstrap(ev, "correct_A", "correct_E", **kw)})
    rows.append({"item": "accuracy E-A RU_SHORT (paired)",
                 **paired_cluster_bootstrap(ev[ev.variant == "RU_SHORT"], "correct_A", "correct_E", **kw)})
    out = ROOT / "outputs/stats/bootstrap_original.csv"
else:
    for f in sorted((ROOT / a.dir).glob("*_run*_scored.csv")):
        s = pd.read_csv(f); add(f"{f.stem} accuracy ALL", s, "correct_v1"); add(f"{f.stem} SCS", s, "correct_v1", "all")
        for v in s.variant.unique():
            add(f"{f.stem} accuracy {v}", s[s.variant == v], "correct_v1")
    out = ROOT / "outputs/stats" / ("bootstrap_" + a.dir.rstrip("/").split("/")[-1] + ".csv")
out.parent.mkdir(parents=True, exist_ok=True)
df = pd.DataFrame(rows); df.to_csv(out, index=False)
print(df[["item", "point", "ci_low", "ci_high", "n_groups"]].round(3).to_string(index=False)); print("saved", out)
