"""Creates one collection workbook per student from the 55 ENGLISH questions in queries.csv (R1).
Question order is randomised per student (fixed seed, recorded). Only English questions are shown;
the original Roman Urdu queries and the lexicon are never shown. Local, no API.
  python scripts/50_prepare_student_sheets.py --students S1,S2,S3,S4,S5
  python scripts/50_prepare_student_sheets.py --template     # structure preview without question text"""
import argparse, json
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Protection, PatternFill
from _common import ROOT, CFG, P, require, write_json, sha256_file
from rsr.student_text import INSTRUCTIONS, BACKGROUND_QUESTIONS

ap = argparse.ArgumentParser(); ap.add_argument("--students", default="S1,S2,S3,S4,S5")
ap.add_argument("--template", action="store_true"); a = ap.parse_args()
seed = CFG["heldout"]["sheet_seed"]
if a.template:
    en = pd.DataFrame({"qid": [f"Q{i:02d}" for i in range(1, 56)],
                       "query": ["<English question filled automatically from queries.csv>"] * 55})
    students, outdir = ["TEMPLATE"], ROOT / "student"
else:
    require(P("queries")); q = pd.read_csv(P("queries"), dtype=str)
    en = q[q.variant == "EN"][["qid", "query"]].reset_index(drop=True)
    assert len(en) == 55, f"expected 55 English questions, found {len(en)}"
    students, outdir = a.students.split(","), ROOT / "data/heldout/blank_sheets"
outdir.mkdir(parents=True, exist_ok=True)
order_log = {}
for k, s in enumerate(students):
    perm = np.random.default_rng(seed + k).permutation(len(en)) if not a.template else np.arange(len(en))
    wb = Workbook(); wi = wb.active; wi.title = "Instructions"
    for i, line in enumerate(INSTRUCTIONS, 1):
        wi.cell(i, 1, line).font = Font(bold=(i == 1), size=12 if i == 1 else 11)
    wi.column_dimensions["A"].width = 110
    ws = wb.create_sheet("Questions")
    hdr = ["No", "Code", "English question", "RU_SHORT (WhatsApp style)", "CM (Roman Urdu + English words)", "Comment"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(1, j, h); c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DDEBF7")
    for i, idx in enumerate(perm, 2):
        vals = [i - 1, en.qid[idx], en["query"][idx], "", "", ""]
        for j, v in enumerate(vals, 1):
            c = ws.cell(i, j, v); c.alignment = Alignment(wrap_text=True, vertical="top")
            c.protection = Protection(locked=(j <= 3))
    for col, w in zip("ABCDEF", [5, 7, 55, 45, 45, 20]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "D2"; ws.protection.sheet = True       # columns A-C locked (no password), D-F editable
    wb2 = wb.create_sheet("Background (optional)")
    wb2.cell(1, 1, "Question").font = Font(bold=True); wb2.cell(1, 2, "Your answer").font = Font(bold=True); wb2.cell(1, 3, "Options")
    for i, (qq, opt) in enumerate(BACKGROUND_QUESTIONS, 2):
        wb2.cell(i, 1, qq); wb2.cell(i, 3, opt)
    wb2.column_dimensions["A"].width = 40; wb2.column_dimensions["B"].width = 25; wb2.column_dimensions["C"].width = 60
    meta = wb.create_sheet("_meta"); meta.cell(1, 1, "student_code"); meta.cell(1, 2, s)
    meta.cell(2, 1, "seed"); meta.cell(2, 2, seed + k); meta.sheet_state = "hidden"
    f = outdir / f"RU-SpellRAG_collection_{s}.xlsx"; wb.save(f)
    order_log[s] = {"file": f.name, "seed": seed + k, "order": [en.qid[i] for i in perm]}
    print("wrote", f)
if not a.template:
    write_json(order_log, outdir / "sheet_orders.json")
