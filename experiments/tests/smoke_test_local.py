"""End-to-end smoke test of every LOCAL script on a SYNTHETIC fixture.
!!! The fixture below is fake, generated test data. It is NOT research data and must never be
!!! copied into data/ or reported. It lives only in a temporary directory deleted after the test.
Run:  python tests/smoke_test_local.py"""
import json, os, pathlib, random, shutil, subprocess, sys, tempfile
import numpy as np
import pandas as pd
from openpyxl import load_workbook

CODE = pathlib.Path(__file__).resolve().parents[1]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="rsr_smoke_SYNTHETIC_"))
import atexit; atexit.register(lambda: shutil.rmtree(tmp, ignore_errors=True))   # always delete fixture
env = dict(os.environ, RSR_ROOT=str(tmp))
rng = random.Random(0)
V = ["EN", "RU_STD", "RU_SHORT", "CM"]


def run(*args, ok=(0,)):
    r = subprocess.run([sys.executable, str(CODE / "scripts" / args[0]), *args[1:]], env=env,
                       capture_output=True, text=True)
    status = "OK " if r.returncode in ok else "FAIL"
    print(f"[{status}] {' '.join(args)}")
    if r.returncode not in ok:
        print(r.stdout[-2000:], r.stderr[-3000:]); raise SystemExit(1)
    return r.stdout


# ---------- SYNTHETIC fixture ----------
(tmp / "data/original").mkdir(parents=True); (tmp / "data/original_outputs").mkdir()
kb = [{"chunk_id": f"C{i:02d}", "title": f"SYNTHETIC topic {i}", "text": f"SYNTHETIC passage {i} with fee {i}000 and 75 percent."} for i in range(1, 22)]
json.dump(kb, open(tmp / "data/original/knowledge_base.json", "w"))
rows = []
for n in range(1, 56):
    for v in V:
        rows.append({"query_id": f"Q{n:02d}_{v}", "qid": f"Q{n:02d}", "variant": v, "query": f"SYNTHETIC {v} question {n}",
                     "gold_chunk_id": f"C{(n - 1) % 21 + 1:02d}", "gold_answer": f"SYNTHETIC answer {n}",
                     "category": "cat" + str(n % 3), "expected_reply_language": "English" if v == "EN" else "Roman Urdu"})
q = pd.DataFrame(rows); q.to_csv(tmp / "data/original/queries.csv", index=False)
od = tmp / "data/original_outputs"
ans = [rng.choice(["SYNTHETIC 75 hai.", "I don’t know.", "SYNTHETIC SAP.", "Mujhe maloom nahi."]) for _ in range(220)]
pd.DataFrame({"query_id": q.query_id, "out": ans}).to_csv(od / "answers_fixed.csv", index=False)
fx = q.copy()
for s in "AE":
    fx[f"answer_{s}"] = ans; fx[f"correct_{s}"] = np.random.default_rng(1 if s == "A" else 2).integers(0, 2, 220)
    fx[f"hit1_{s}"] = np.random.default_rng(3).integers(0, 2, 220); fx[f"abstain_{s}"] = 0; fx[f"lang_ok_{s}"] = 1
fx["retrieved_E"] = "C01|C02|C03"; fx.to_csv(od / "fixed_results.csv", index=False)
abl = pd.concat([pd.DataFrame({"hit@1": np.random.default_rng(k).integers(0, 2, 220), "recall@3": 1, "mrr": 0.5,
                               "variant": q.variant, "config": c}) for k, c in enumerate("ABCDE")])
abl.to_csv(od / "ablation_retrieval.csv", index=False)
pd.DataFrame({"query_id": q.query_id, "variant": q.variant, "correct": 1, "retrieved": "C01|C02|C03"}).to_csv(od / "baseline_results.csv", index=False)

# ---------- tests ----------
run("01_validate_inputs.py")                       # missing optional Drive files are reported, not fatal
run("02_audit_e_cache.py")
run("05_reproduce_paper_numbers.py")               # synthetic -> mismatches expected, must not crash
run("31_bootstrap_ci.py", "--source", "original")
gd = tmp / "outputs/generation/small__original"; gd.mkdir(parents=True)
for k in (1, 2, 3):
    pd.DataFrame({"query_id": q.query_id, "qid": q.qid, "variant": q.variant, "query": q["query"],
                  "expected_reply_language": q.expected_reply_language, "system": "E", "run_id": k,
                  "context_ids": "C01|C02|C03", "answer": [rng.choice(ans) for _ in range(220)]}).to_csv(gd / f"E_run{k}.csv", index=False)
    with open(gd / f"E_run{k}.jsonl", "w") as f:
        for i in range(5):
            f.write(json.dumps({"key": f"k{k}{i}", "system": "E", "output": "x", "latency_s": 0.5 + i / 10,
                                "usage": {"prompt_tokens": 900, "completion_tokens": 60}}) + "\n")
run("30_evaluate_answers.py", "--dir", "outputs/generation/small__original")
run("31_bootstrap_ci.py", "--source", "scored", "--dir", "outputs/generation/small__original")
run("34_repeat_runs.py", "--system", "E")
run("33_cost_latency.py")
run("02_audit_e_cache.py")                         # stage 2 now active
run("32_language_eval.py", "export", "--raters", "R1,R2")
for r in ("R1", "R2"):
    f = tmp / f"outputs/language/language_labels_{r}.xlsx"; wb = load_workbook(f); ws = wb.active
    for i in range(2, ws.max_row + 1):
        ws.cell(i, 3, rng.choice(["English", "Roman Urdu", "Language-neutral"]))
    wb.save(f)
run("32_language_eval.py", "score", "--raters", "R1,R2")
# corpus
pdir = tmp / "data/prospectus"; (pdir / "manual_tables").mkdir(parents=True)
(pdir / "prospectus.txt").write_text("\n\n".join(f"SYNTHETIC section {i}. " + " ".join(["word"] * rng.randint(40, 300)) for i in range(120)))
(pdir / "manual_tables/fees.txt").write_text("SYNTHETIC fee table\nfee 53,500 per semester")
run("40_build_corpus.py")
run("41_gold_candidates.py")
f = tmp / "data/derived/gold_labeling_sheet.xlsx"; d = pd.read_excel(f, dtype=str).fillna("")
d["is_gold (Y/N)"] = d["is_gold (Y/N)"].replace("", "N"); d.to_excel(f, index=False)
run("42_ingest_gold_labels.py")
# students
run("50_prepare_student_sheets.py", "--students", "S1,S2")
for s in ("S1", "S2"):
    src = tmp / f"data/heldout/blank_sheets/RU-SpellRAG_collection_{s}.xlsx"
    wb = load_workbook(src); ws = wb["Questions"]
    for i in range(2, ws.max_row + 1):
        ws.cell(i, 4, f"synthetic short {s} {i}"); ws.cell(i, 5, f"synthetic cm {s} {i}" if i % 7 else "")
    wb.save(tmp / f"data/heldout/raw/{s}.xlsx") if (tmp / "data/heldout/raw").mkdir(parents=True, exist_ok=True) is None else None
run("51_ingest_student_sheets.py")
run("52_annotator_agreement.py")
hq = pd.read_csv(tmp / "data/heldout/heldout_queries.csv")
assert len(hq) == 2 * 55 * 2 - len(pd.read_csv(tmp / "data/heldout/excluded_rows.csv")), "ingest row count"
# dry runs must not need an API key or network
env.pop("GROQ_API_KEY", None)
run("20_translate.py", "--queryset", "heldout")
run("21_generate.py", "--system", "ORACLE", "--run-id", "1")
shutil.rmtree(tmp)
print("\nALL LOCAL SMOKE TESTS PASSED (synthetic fixture deleted)")
