"""Spelling variation across annotators (R11) and RU-Norm lexicon coverage on held-out queries (R1).
Local, no API. The original paper annotator is included as 'S0' (from queries.csv).
There is no 'correct' spelling: these numbers describe VARIATION, not errors."""
import itertools, re
import pandas as pd
from _common import ROOT, P, require
from rsr.ru_norm_v1 import CANON, LEX
from rsr.stats import norm_edit_distance
from rsr.io_utils import load_kb, doc_text

require(P("heldout_queries"), P("queries"), P("kb_small"))
h = pd.read_csv(P("heldout_queries"), dtype=str); o = pd.read_csv(P("queries"), dtype=str)
o = o[o.variant.isin(["RU_SHORT", "CM"])].assign(annotator_id="S0")
allq = pd.concat([o, h], ignore_index=True)
tok = lambda s: re.findall(r"[a-z]+", str(s).lower())
canon = set(w for c in CANON for w in c.split()); variants = set(LEX)
kbvocab = set(w for c in load_kb(P("kb_small")) for w in tok(doc_text(c)))
s0vocab = set(w for t in o["query"] for w in tok(t))
pair_rows = []
for (qid, form), g in allq.groupby(["qid", "variant"]):
    for (a1, t1), (a2, t2) in itertools.combinations(zip(g.annotator_id, g["query"]), 2):
        x, y = set(tok(t1)), set(tok(t2))
        pair_rows.append({"qid": qid, "form": form, "pair": f"{a1}-{a2}", "with_S0": "S0" in (a1, a2),
                          "exact_same": int(t1.strip().lower() == t2.strip().lower()),
                          "norm_edit_distance": norm_edit_distance(t1, t2),
                          "token_jaccard": len(x & y) / len(x | y) if x | y else 1.0})
pr = pd.DataFrame(pair_rows)
print("Pairwise spelling variation (mean over questions):")
print(pr.groupby(["form", "with_S0"])[["exact_same", "norm_edit_distance", "token_jaccard"]].mean().round(3))
cov = []
for (ann, form), g in allq.groupby(["annotator_id", "variant"]):
    toks = [w for t in g["query"] for w in tok(t)]
    n = len(toks)
    is_var = sum(w in variants for w in toks); is_can = sum(w in canon for w in toks)
    unseen = [w for w in toks if w not in variants and w not in canon and w not in kbvocab and w not in s0vocab]
    cov.append({"annotator": ann, "form": form, "tokens": n, "known_variant_rate": is_var / n,
                "canonical_rate": is_can / n, "unseen_token_rate": len(unseen) / n,
                "top_unseen": " ".join(pd.Series(unseen).value_counts().head(15).index)})
cv = pd.DataFrame(cov); print("\nLexicon coverage per annotator:"); print(cv.drop(columns="top_unseen").round(3).to_string(index=False))
od = ROOT / "outputs/stats"; od.mkdir(parents=True, exist_ok=True)
pr.to_csv(od / "annotator_pairwise.csv", index=False); cv.to_csv(od / "lexicon_coverage_heldout.csv", index=False)
