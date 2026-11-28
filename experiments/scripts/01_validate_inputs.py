"""Validate user-provided inputs and write data/MANIFEST_CHECKSUMS.json. Local, no API.
Checks: KB schema, 21 chunks, queries schema, 220 rows, 55x4 forms, gold ids exist,
lexicon/prompt/checker hashes, presence of original Drive outputs and their row counts."""
import json, sys
import pandas as pd
from _common import ROOT, CODE, CFG, P, write_json, sha256_file, now_utc
from rsr.io_utils import load_kb, load_queries, ValidationError

report, problems = {"time_utc": now_utc(), "files": {}}, []
def rel(path):
    for base in (ROOT, CODE):
        try: return str(path.relative_to(base))
        except ValueError: pass
    return str(path)
def add(path, **info):
    if path.exists():
        report["files"][rel(path)] = {"sha256": sha256_file(path), **info}
    else:
        report["files"][rel(path)] = {"MISSING": True, **info}; problems.append(f"missing {rel(path)}")

kb_ids = None
kb_path, q_path = P("kb_small"), P("queries")
if kb_path.exists():
    try:
        kb = load_kb(kb_path); kb_ids = [c["chunk_id"] for c in kb]
        add(kb_path, n_chunks=len(kb), ids=kb_ids)
        if len(kb) != 21: problems.append(f"KB has {len(kb)} chunks, paper says 21")
    except ValidationError as e:
        problems.append(f"KB invalid: {e}"); add(kb_path)
else:
    add(kb_path)
if q_path.exists():
    try:
        q = load_queries(q_path, kb_ids=kb_ids, expect_rows=220)
        cnt = q.groupby("qid").variant.nunique()
        if len(cnt) != 55 or (cnt != 4).any(): problems.append("queries are not 55 questions x 4 forms")
        add(q_path, rows=len(q), questions=int(q.qid.nunique()),
            per_variant=q.variant.value_counts().to_dict(), categories=q.category.value_counts().to_dict())
    except ValidationError as e:
        problems.append(f"queries invalid: {e}"); add(q_path)
else:
    add(q_path)

# frozen code
for f in ["ru_norm_v1", "prompts_v1", "checker_v1", "langdetect_v1"]:
    add(CODE / "src" / "rsr" / f"{f}.py")
for nb in ["baseline_rag.ipynb", "fix_rag.ipynb"]:
    add(CODE / "original" / nb)

# original Drive outputs (copied by the user into data/original_outputs/)
EXPECT = {"answers.csv": 220, "judge.csv": 220, "baseline_answers.csv": 220, "baseline_results.csv": 220,
          "translations.csv": 220, "answers_fixed.csv": 220, "ablation_retrieval.csv": 1100,
          "fixed_results.csv": 220, "manual_check_fixed.csv": 220}
od = P("original_outputs")
for name, n in EXPECT.items():
    f = od / name
    if f.exists():
        d = pd.read_csv(f)
        add(f, rows=len(d), columns=list(d.columns))
        if len(d) != n: problems.append(f"{name}: {len(d)} rows, expected {n}")
    else:
        add(f)
for extra in sorted(od.glob("*")) if od.exists() else []:
    if extra.name not in EXPECT and extra.is_file():
        add(extra, note="extra file (not expected by name)")

report["problems"] = problems
write_json(report, ROOT / "data" / "MANIFEST_CHECKSUMS.json")
print(json.dumps(report["problems"], indent=2))
print(f"\n{len(problems)} problem(s). Full report: data/MANIFEST_CHECKSUMS.json")
sys.exit(1 if any("invalid" in x for x in problems) else 0)
