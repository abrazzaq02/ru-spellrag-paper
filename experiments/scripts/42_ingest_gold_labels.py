"""Reads the human-filled gold_labeling_sheet.xlsx -> data/derived/gold_large.csv (qid, gold_ids).
Refuses to run if any row is unlabelled. Local, no API."""
import pandas as pd
from _common import ROOT, P, require
f = ROOT / "data/derived/gold_labeling_sheet.xlsx"; require(f)
d = pd.read_excel(f, dtype=str).fillna("")
d["lab"] = d["is_gold (Y/N)"].str.strip().str.upper()
bad = d[~d.lab.isin(["Y", "N"])]
if len(bad):
    raise SystemExit(f"{len(bad)} rows not labelled Y/N, e.g. {bad[['qid', 'candidate_chunk_id']].head().values.tolist()}")
g = d[d.lab == "Y"].groupby("qid").candidate_chunk_id.apply(lambda s: "|".join(sorted(s))).reset_index(name="gold_ids")
missing = sorted(set(d.qid) - set(g.qid))
if missing:
    raise SystemExit(f"questions with no gold chunk: {missing}")
g.to_csv(P("gold_large"), index=False)
print(f"saved {P('gold_large')}: {len(g)} questions, mean {g.gold_ids.str.count('[|]').add(1).mean():.2f} gold chunks/question")
