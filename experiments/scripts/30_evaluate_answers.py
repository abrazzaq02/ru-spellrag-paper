"""Scores generation outputs with the paper's v1 checker/detector (+ separate v2 abstention column),
and writes a manual verification sheet. Local, no API.
  python scripts/30_evaluate_answers.py --dir outputs/generation/small__original"""
import argparse, pathlib
import pandas as pd
from _common import ROOT, P
from rsr.eval_utils import evaluate_answers, scs

ap = argparse.ArgumentParser(); ap.add_argument("--dir", required=True); a = ap.parse_args()
d = ROOT / a.dir
q = pd.read_csv(P("queries"), dtype=str)
gold = dict(zip(q.qid, q.gold_answer))
allr = []
for f in sorted(d.glob("*_run*.csv")):
    if f.name.endswith("_scored.csv"):
        continue
    g = pd.read_csv(f, dtype=str, keep_default_na=False)
    s = evaluate_answers(g); s.to_csv(f.with_name(f.stem + "_scored.csv"), index=False)
    sheet = s[["query_id", "query", "context_ids", "answer", "correct_v1"]].copy()
    sheet.insert(3, "gold_answer", s.qid.map(gold))
    sheet["manual_correct (1/0)"] = ""; sheet["notes"] = ""
    sheet.to_excel(f.with_name(f.stem + "_MANUAL_CHECK.xlsx"), index=False)
    allr.append(s)
    print(f"{f.name}: acc_v1={s.correct_v1.mean():.3f} SCS={scs(s, 'correct_v1'):.3f} "
          f"abstain_v1={s.abstain_v1.sum()} abstain_v2={s.abstain_v2.sum()} errors={(s.answer == 'ERROR').sum()}")
if allr:
    pd.concat(allr).to_csv(d / "all_scored.csv", index=False)
    print("Manual check sheets written next to each run (*_MANUAL_CHECK.xlsx). Numbers are NOT final until manually verified.")
