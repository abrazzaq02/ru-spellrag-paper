"""Variance across the 5 independent E runs (R7). Local, no API.
Reports per-run accuracy/SCS, mean +- SD, per-query flip rate, Fleiss' kappa of correctness across runs.
Uses MANUAL labels if a *_MANUAL_CHECK.xlsx has 'manual_correct (1/0)' filled, else v1 checker (flagged)."""
import argparse
import numpy as np
import pandas as pd
from _common import ROOT
from rsr.stats import fleiss_kappa

ap = argparse.ArgumentParser(); ap.add_argument("--dir", default="outputs/generation/small__original")
ap.add_argument("--system", default="E"); a = ap.parse_args()
d = ROOT / a.dir
runs = sorted(d.glob(f"{a.system}_run*_scored.csv"))
if len(runs) < 2:
    raise SystemExit(f"need >= 2 scored runs of {a.system} in {d}")
cols, src = {}, {}
for f in runs:
    s = pd.read_csv(f).set_index("query_id")
    man = f.with_name(f.name.replace("_scored.csv", "_MANUAL_CHECK.xlsx"))
    lab = s.correct_v1; src[f.stem] = "v1 checker (NOT manually verified)"
    if man.exists():
        m = pd.read_excel(man).set_index("query_id")["manual_correct (1/0)"]
        if m.notna().all() and (m.astype(str).str.strip() != "").all():
            lab = m.astype(int); src[f.stem] = "manual"
    cols[f.stem] = lab
    meta = s[["qid", "variant"]]
M = pd.DataFrame(cols).join(meta)
runcols = list(cols)
per_run = pd.DataFrame({"accuracy": M[runcols].mean(), "SCS": M.groupby("qid")[runcols].min().mean(),
                        "labels": pd.Series(src)})
print(per_run.round(3))
print(f"\naccuracy mean={per_run.accuracy.mean():.3f} sd={per_run.accuracy.std(ddof=1):.3f}; "
      f"SCS mean={per_run.SCS.mean():.3f} sd={per_run.SCS.std(ddof=1):.3f}")
flip = (M[runcols].nunique(axis=1) > 1)
print(f"queries whose correctness differs across runs: {flip.sum()} / {len(M)} ({flip.mean():.1%})")
print(f"Fleiss' kappa (correctness across runs): {fleiss_kappa(M[runcols].values):.3f}")
print(M[flip].groupby("variant").size().rename("flips per form"))
out = ROOT / "outputs/stats" / f"repeat_runs_{a.system}.csv"; out.parent.mkdir(parents=True, exist_ok=True)
per_run.to_csv(out); M[flip].to_csv(out.with_name(f"repeat_runs_{a.system}_flips.csv"))
