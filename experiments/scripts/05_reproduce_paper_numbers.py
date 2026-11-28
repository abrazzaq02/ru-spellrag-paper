"""Recomputes every reproducible number in the paper from the ORIGINAL saved outputs and compares it with
the printed value (config/paper_reported_values.yaml). Local, no API. Addresses audit finding I-2.
Inputs: data/original_outputs/{fixed_results.csv, ablation_retrieval.csv, baseline_results.csv}"""
import yaml
import pandas as pd
from _common import ROOT, CODE, P, require
from rsr.stats import mcnemar_exact
from rsr.eval_utils import is_abstain_v2

od = P("original_outputs")
require(od / "fixed_results.csv", od / "ablation_retrieval.csv", od / "baseline_results.csv", P("queries"))
PV = yaml.safe_load(open(CODE / "config/paper_reported_values.yaml"))
q = pd.read_csv(P("queries"), dtype=str)
ev = pd.read_csv(od / "fixed_results.csv")
abl = pd.read_csv(od / "ablation_retrieval.csv"); abl["query_id"] = list(q.query_id) * (len(abl) // len(q))
abl = abl.merge(q[["query_id", "qid"]], on="query_id")
base = pd.read_csv(od / "baseline_results.csv")
ORDER = ["EN", "RU_STD", "RU_SHORT", "CM"]
rows = []
def cmp(item, paper, ours, tol=0.0006):
    ok = abs(float(paper) - float(ours)) <= tol if isinstance(paper, float) else int(paper) == int(ours)
    rows.append({"item": item, "paper": paper, "recomputed": round(float(ours), 4), "match": "yes" if ok else "NO"})

for v in ORDER:
    t2 = PV["table2_baseline"][v]; e = ev[ev.variant == v]; b = abl[(abl.config == "A") & (abl.variant == v)]
    cmp(f"T2 {v} hit@1", t2[0], b["hit@1"].mean()); cmp(f"T2 {v} recall@3", t2[1], b["recall@3"].mean())
    cmp(f"T2 {v} MRR", t2[2], b["mrr"].mean()); cmp(f"T2 {v} accuracy", t2[3], e.correct_A.mean())
    cmp(f"T2 {v} dont_know", t2[4], e.abstain_A.sum()); cmp(f"T2 {v} lang", t2[5], e.lang_ok_A.mean())
    t4 = PV["table4"][v]
    cmp(f"T4 {v} dont_know E", t4[3], e.abstain_E.sum()); cmp(f"T4 {v} lang E", t4[5], e.lang_ok_E.mean())
    cmp(f"Fig1 {v} accuracy E", PV["fig1_accuracy_E"][v], e.correct_E.mean())
    cmp(f"LLM judge {v}", PV["llm_judge_accuracy"][v], base[base.variant == v].correct.mean())
for c, vals in PV["table3_hit1"].items():
    s = abl[abl.config == c]
    for v, val in zip(ORDER, vals[:4]):
        cmp(f"T3 {c} hit@1 {v}", val, s[s.variant == v]["hit@1"].mean())
    cmp(f"T3 {c} recall@3 all", vals[4], s["recall@3"].mean()); cmp(f"T3 {c} MRR all", vals[5], s["mrr"].mean())
cmp("overall acc A", PV["overall_accuracy"]["A"], ev.correct_A.mean())
cmp("overall acc E", PV["overall_accuracy"]["E"], ev.correct_E.mean())
pq = ev.groupby("qid")[["correct_A", "correct_E", "hit1_A", "hit1_E"]].min()
cmp("SCS A", PV["scs"]["A"], pq.correct_A.mean()); cmp("SCS E", PV["scs"]["E"], pq.correct_E.mean())
cmp("retrieval consistency A", PV["retrieval_consistency"]["A"], pq.hit1_A.mean())
cmp("retrieval consistency E", PV["retrieval_consistency"]["E"], pq.hit1_E.mean())
cmp("SCS now pass", PV["scs_transitions"]["now_pass"], ((pq.correct_A == 0) & (pq.correct_E == 1)).sum())
cmp("SCS now fail", PV["scs_transitions"]["now_fail"], ((pq.correct_A == 1) & (pq.correct_E == 0)).sum())
m = mcnemar_exact(ev.correct_A, ev.correct_E)
cmp("McNemar answers fixed", PV["mcnemar_answers"]["fixed"], m["fixed (0->1)"]); cmp("McNemar answers broken", PV["mcnemar_answers"]["broken"], m["broken (1->0)"])
cmp("McNemar answers p", PV["mcnemar_answers"]["p"], m["p_exact"], 0.0006)
m = mcnemar_exact(ev.hit1_A, ev.hit1_E)
cmp("McNemar hit@1 fixed", PV["mcnemar_hit1"]["fixed"], m["fixed (0->1)"]); cmp("McNemar hit@1 broken", PV["mcnemar_hit1"]["broken"], m["broken (1->0)"])
ra = abl[abl.config == "A"].set_index("query_id")["recall@3"]; re_ = abl[abl.config == "E"].set_index("query_id")["recall@3"]
m = mcnemar_exact(ra.loc[q.query_id], re_.loc[q.query_id])
cmp("McNemar recall@3 fixed", PV["mcnemar_recall3"]["fixed"], m["fixed (0->1)"]); cmp("McNemar recall@3 p", PV["mcnemar_recall3"]["p"], m["p_exact"])
s = ev[ev.variant == "RU_SHORT"]; m = mcnemar_exact(s.correct_A, s.correct_E)
cmp("McNemar RU_SHORT fixed", PV["mcnemar_ru_short_answers"]["fixed"], m["fixed (0->1)"]); cmp("McNemar RU_SHORT p", PV["mcnemar_ru_short_answers"]["p"], m["p_exact"])
cmp("acc | gold@1 (A)", PV["baseline_accuracy_given_hit1"]["hit"], ev[ev.hit1_A == 1].correct_A.mean())
cmp("acc | gold not @1 (A)", PV["baseline_accuracy_given_hit1"]["miss"], ev[ev.hit1_A == 0].correct_A.mean())
# per-category RU_SHORT Hit@1 for A (paper: conduct 33%, refund 50%, grading 100%)
if "category" in ev.columns:
    rs = ev[ev.variant == "RU_SHORT"].groupby("category").hit1_A.mean()
    for cat, val in [("conduct", 1/3), ("refund", 0.5), ("grading", 1.0)]:
        if cat in rs.index: cmp(f"RU_SHORT hit@1 A category={cat}", round(val, 3), rs[cat], 0.006)
# extra, not in paper: abstentions after apostrophe normalisation (finding I-10)
extra = {f"abstain_v2 {s} {v}": int(ev[ev.variant == v][f"answer_{s}"].apply(is_abstain_v2).sum()) for s in "AE" for v in ORDER}
df = pd.DataFrame(rows)
out = ROOT / "outputs/audit/paper_reproduction.md"; out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("# Reproduction of printed paper numbers from saved outputs\n\n" + df.to_string(index=False) +
               f"\n\nMismatches: {(df.match == 'NO').sum()} of {len(df)}\n\n## Extra (v2 abstention count, not in paper)\n" +
               "\n".join(f"- {k}: {v}" for k, v in extra.items()) +
               "\n\nNot recomputable from saved files: checker-vs-manual agreement (needs your manual labels) and Table V error types (needs your hand classification).\n",
               encoding="utf-8")
print(df.to_string(index=False)); print(f"\nMismatches: {(df.match == 'NO').sum()} / {len(df)}"); print(extra)
