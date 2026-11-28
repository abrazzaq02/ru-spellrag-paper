"""Investigates the 196 cached E answers (audit finding I-1). Local, no API.

Stage 1 (now): consistency of original files.
  - answers_fixed.csv (query_id,out) vs fixed_results.csv answer_E: identical?
  - which query_ids were in the 196 cached vs the 24 generated in the final session
    (notebook log shows the 24 were the last items: progress lines 10/24=Q52_RU_STD, 20/24=Q54_CM).
Stage 2 (after clean runs exist): contamination test.
  - exact-match and correctness agreement between ORIGINAL E answers and each clean run,
    compared with the clean-vs-clean agreement distribution. If original-vs-clean agreement on the
    196 cached items is within the clean-vs-clean range, there is no evidence of contamination.
Writes outputs/audit/e_cache_audit.md"""
import itertools, json
import pandas as pd
from _common import ROOT, P, require
from rsr.checker_v1 import check

od = P("original_outputs")
require(od / "answers_fixed.csv", od / "fixed_results.csv", P("queries"))
q = pd.read_csv(P("queries"), dtype=str)
order = q.query_id.tolist()
cache = pd.read_csv(od / "answers_fixed.csv", dtype=str, keep_default_na=False)
fixed = pd.read_csv(od / "fixed_results.csv", dtype=str, keep_default_na=False)
lines = ["# E-cache audit (finding I-1)\n"]
lines.append(f"- answers_fixed.csv rows: {len(cache)}; unique query_ids: {cache.query_id.nunique()}")
err = (cache.out == "ERROR").sum(); lines.append(f"- ERROR rows in cache file: {err}")
m = cache.drop_duplicates("query_id", keep="last").set_index("query_id").out
same = (fixed.set_index("query_id").answer_E == m.reindex(fixed.query_id).values).mean()
lines.append(f"- answer_E in fixed_results.csv identical to cache file: {same:.1%}")
# run_cached appended rows in generation order, so the LAST 24 rows of the file are the final session.
last24 = cache.query_id.tolist()[-24:]
lines.append(f"- Last 24 rows of answers_fixed.csv (= generated in the final session): {last24[0]} .. {last24[-1]}")
lines.append(f"- Matches notebook log (10/24=Q52_RU_STD, 20/24=Q54_CM): "
             f"{len(last24) == 24 and last24[9] == 'Q52_RU_STD' and last24[19] == 'Q54_CM'}")
cached_ids = [i for i in cache.query_id.tolist()[:-24]]
lines.append(f"- Loaded from an earlier session: {len(cached_ids)} items ({cached_ids[0]} .. {cached_ids[-1]})")
lines.append("\nThe cache key in the original notebook is query_id only, so the files alone cannot prove "
             "which retrieval contexts the 196 answers were generated with. See Stage 2.\n")

runs = sorted((ROOT / "outputs" / "generation" / "small__original").glob("E_run*.csv"))
if len(runs) >= 2:
    R = {f.stem: pd.read_csv(f, dtype=str, keep_default_na=False).set_index("query_id").answer for f in runs}
    orig = fixed.set_index("query_id").answer_E
    qid = {r.query_id: r.qid for r in q.itertuples()}
    def agree(a, b, ids):
        ex = sum(a[i] == b[i] for i in ids) / len(ids)
        co = sum(check(qid[i], a[i]) == check(qid[i], b[i]) for i in ids) / len(ids)
        return ex, co
    cached = cached_ids
    lines.append("## Stage 2: agreement on the 196 cached items\n\n| pair | exact text match | same correctness |\n|---|---|---|")
    cc = []
    for (n1, a), (n2, b) in itertools.combinations(R.items(), 2):
        ex, co = agree(a, b, cached); cc.append(co); lines.append(f"| {n1} vs {n2} | {ex:.1%} | {co:.1%} |")
    oc = []
    for n, a in R.items():
        ex, co = agree(orig, a, cached); oc.append(co); lines.append(f"| ORIGINAL vs {n} | {ex:.1%} | {co:.1%} |")
    lines.append(f"\nClean-vs-clean correctness agreement range: {min(cc):.1%}-{max(cc):.1%}; "
                 f"original-vs-clean: {min(oc):.1%}-{max(oc):.1%}.")
    lines.append("Interpretation rule (fixed in advance): if original-vs-clean is below the clean-vs-clean "
                 "minimum, treat the original E answers as possibly contaminated and report the clean runs "
                 "as the primary E result; otherwise report no evidence of contamination.")
else:
    lines.append("## Stage 2: not run yet (needs >= 2 clean E runs from 21_generate.py)")
out = ROOT / "outputs" / "audit" / "e_cache_audit.md"; out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines), encoding="utf-8"); print("\n".join(lines))
