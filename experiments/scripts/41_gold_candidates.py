"""Multi-gold labelling support for the large corpus (R2). Local, no API.
For each question, lists candidate chunks that MAY contain the answer, found by the paper's key-fact
patterns (chunk text must match every pattern of that question). This is only a suggestion list:
a human decides. Questions whose patterns are only generic yes/no patterns are flagged 'weak'.
Output: data/derived/gold_labeling_sheet.xlsx (fill column is_gold with Y/N)."""
import re
import pandas as pd
from _common import ROOT, P, require
from rsr.io_utils import load_kb, doc_text
from rsr.checker_v1 import KEY, NEG, YES

require(P("kb_large"), P("queries")); kb = load_kb(P("kb_large"))
q = pd.read_csv(P("queries"), dtype=str); en = q[q.variant == "EN"].set_index("qid")
rows = []
for qid, pats in KEY.items():
    weak = all(p in (NEG, YES) or p.startswith(NEG) for p in pats)
    orig = en.loc[qid, "gold_chunk_id"]
    for c in kb:
        t = doc_text(c).lower()
        hit = (not weak) and all(re.search(p, t, re.I) for p in pats)
        if c["chunk_id"] == orig or hit:
            rows.append({"qid": qid, "english_question": en.loc[qid, "query"], "gold_answer": en.loc[qid, "gold_answer"],
                         "candidate_chunk_id": c["chunk_id"], "is_original_gold": c["chunk_id"] == orig,
                         "pattern_match": hit, "weak_patterns": weak, "chunk_text": doc_text(c)[:1500],
                         "is_gold (Y/N)": "Y" if c["chunk_id"] == orig else ""})
df = pd.DataFrame(rows); out = ROOT / "data/derived/gold_labeling_sheet.xlsx"; df.to_excel(out, index=False)
print(f"{len(df)} candidate rows for {df.qid.nunique()} questions; weak-pattern questions: "
      f"{sorted(df[df.weak_patterns].qid.unique())} (check these manually with a text search)")
print("saved", out)
