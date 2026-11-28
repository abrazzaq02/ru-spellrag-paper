"""Ingests completed student workbooks (put them in data/heldout/raw/) -> data/heldout/heldout_queries.csv.
Text is kept EXACTLY as typed (only leading/trailing whitespace stripped). Nothing is invented or corrected.
Blocking problems (empty cell, '?' skip) -> row excluded and listed. Non-blocking flags (Urdu script,
identical to English, RU_SHORT == CM, looks like English) -> row KEPT and listed for human review.
Local, no API."""
import re
import pandas as pd
from _common import ROOT, P, require, write_json, sha256_file
require(P("queries"))
q = pd.read_csv(P("queries"), dtype=str); en = q[q.variant == "EN"].set_index("qid")
raw = sorted((ROOT / "data/heldout/raw").glob("*.xlsx"))
if not raw:
    raise SystemExit("no completed workbooks in data/heldout/raw/")
URDU = re.compile(r"[؀-ۿ]")
rows, flags, excluded, files, background = [], [], [], {}, {}
for f in raw:
    meta = pd.read_excel(f, sheet_name="_meta", header=None)
    s = str(meta.iloc[0, 1]); files[s] = {"file": f.name, "sha256": sha256_file(f)}
    try:
        b = pd.read_excel(f, sheet_name="Background (optional)", dtype=str).fillna("")
        background[s] = dict(zip(b.iloc[:, 0], b.iloc[:, 1]))
    except Exception:
        pass
    d = pd.read_excel(f, sheet_name="Questions", dtype=str).fillna("")
    for r in d.itertuples(index=False):
        qid, eng = r[1], r[2]
        for form, text in (("RU_SHORT", r[3]), ("CM", r[4])):
            t = str(text).strip()
            if t in ("", "?"):
                excluded.append({"student": s, "qid": qid, "form": form, "reason": "empty or skipped"}); continue
            fl = []
            if URDU.search(t): fl.append("urdu_script")
            if t.lower().rstrip("?") == str(eng).lower().rstrip("?"): fl.append("identical_to_english")
            ew = set(re.findall(r"[a-z]+", str(eng).lower())); tw = re.findall(r"[a-z]+", t.lower())
            if form == "RU_SHORT" and tw and sum(w in ew for w in tw) / len(tw) > 0.8: fl.append("mostly_english_words")
            if fl: flags.append({"student": s, "qid": qid, "form": form, "query": t, "flags": ",".join(fl)})
            rows.append({"query_id": f"{qid}_{form}_{s}", "qid": qid, "variant": form, "query": t,
                         "gold_chunk_id": en.loc[qid, "gold_chunk_id"], "gold_answer": en.loc[qid, "gold_answer"],
                         "category": en.loc[qid, "category"], "expected_reply_language": "Roman Urdu",
                         "annotator_id": s})
    d2 = pd.DataFrame(rows)
    sh = d2[d2.annotator_id == s].pivot_table(index="qid", columns="variant", values="query", aggfunc="first")
    for qid, r in sh.iterrows():
        if r.get("RU_SHORT") and r.get("RU_SHORT") == r.get("CM"):
            flags.append({"student": s, "qid": qid, "form": "both", "query": r["RU_SHORT"], "flags": "ru_short_equals_cm"})
out = pd.DataFrame(rows); P("heldout_queries").parent.mkdir(parents=True, exist_ok=True)
out.to_csv(P("heldout_queries"), index=False)
pd.DataFrame(flags).to_csv(ROOT / "data/heldout/review_flags.csv", index=False)
pd.DataFrame(excluded).to_csv(ROOT / "data/heldout/excluded_rows.csv", index=False)
write_json({"files": files, "background": background, "n_rows": len(out),
            "per_student": out.annotator_id.value_counts().to_dict()}, ROOT / "data/heldout/ingest_report.json")
print(f"{len(out)} queries from {len(files)} students; {len(flags)} flagged for review; {len(excluded)} excluded")
print("Review data/heldout/review_flags.csv before running experiments.")
