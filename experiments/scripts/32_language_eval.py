"""Improved reply-language evaluation (R8). Local, no API. Two steps:
  export: python scripts/32_language_eval.py export --raters R1,R2
          -> outputs/language/language_labels_<rater>.xlsx (same rows, independent copies, shuffled
             identically, expected language and system HIDDEN to avoid bias)
  score : python scripts/32_language_eval.py score --raters R1,R2
          -> Cohen's kappa, detector-vs-manual confusion, language accuracy incl./excl. neutral replies
Rows: the paper's A and E answers (fixed_results.csv) + any *_run*_scored.csv in outputs/generation/."""
import argparse
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.worksheet.datavalidation import DataValidation
from _common import ROOT, P, require
from rsr.eval_utils import LANG_LABELS
from rsr.langdetect_v1 import is_roman_urdu
from rsr.stats import cohen_kappa

ap = argparse.ArgumentParser(); ap.add_argument("step", choices=["export", "score"])
ap.add_argument("--raters", default="R1,R2"); ap.add_argument("--seed", type=int, default=20261127)
a = ap.parse_args(); raters = a.raters.split(","); od = ROOT / "outputs/language"; od.mkdir(parents=True, exist_ok=True)
key_f = od / "language_items_KEY.csv"

if a.step == "export":
    require(P("original_outputs") / "fixed_results.csv")
    ev = pd.read_csv(P("original_outputs") / "fixed_results.csv", dtype=str, keep_default_na=False)
    items = []
    for s in "AE":
        items.append(ev[["query_id", "expected_reply_language"]].assign(source=f"paper_{s}", answer=ev[f"answer_{s}"]))
    for f in sorted((ROOT / "outputs/generation").rglob("*_run*_scored.csv")):
        g = pd.read_csv(f, dtype=str, keep_default_na=False)
        items.append(g[["query_id", "expected_reply_language", "answer"]].assign(source=f.parent.name + "/" + f.stem))
    it = pd.concat(items, ignore_index=True)
    it = it.sample(frac=1, random_state=a.seed).reset_index(drop=True); it.insert(0, "item_id", [f"L{i:05d}" for i in range(len(it))])
    it.to_csv(key_f, index=False)
    for r in raters:
        sheet = it[["item_id", "answer"]].assign(label="", notes="")
        f = od / f"language_labels_{r}.xlsx"; sheet.to_excel(f, index=False)
        wb = load_workbook(f); ws = wb.active
        dv = DataValidation(type="list", formula1='"' + ",".join(LANG_LABELS) + '"', allow_blank=True)
        ws.add_data_validation(dv); dv.add(f"C2:C{len(sheet) + 1}"); ws.column_dimensions["B"].width = 90
        ws2 = wb.create_sheet("Instructions")
        for i, t in enumerate(["Label the LANGUAGE of each reply (not its correctness).",
                               "English = English sentence(s).  Roman Urdu = Urdu in Latin letters (English loan words allowed).",
                               "Mixed = clearly both languages as sentences.  Urdu script present = any Arabic-script Urdu characters.",
                               "Language-neutral = only numbers/names/abbreviations, e.g. '30 marks.', 'Rs. 53,500.', 'SAP.'",
                               "Error/empty = no usable reply.  Work independently; do not discuss with the other rater."], 1):
            ws2.cell(i, 1, t)
        wb.save(f); print("wrote", f, len(sheet), "rows")
else:
    require(key_f, *[od / f"language_labels_{r}.xlsx" for r in raters])
    key = pd.read_csv(key_f, dtype=str, keep_default_na=False)
    for r in raters:
        lab = pd.read_excel(od / f"language_labels_{r}.xlsx", dtype=str).set_index("item_id").label
        key[r] = key.item_id.map(lab).fillna("")
    lab_ok = key[(key[raters] != "").all(axis=1)].copy()
    print(f"items fully labelled by all raters: {len(lab_ok)} / {len(key)}")
    if len(raters) >= 2:
        print(f"Cohen's kappa {raters[0]} vs {raters[1]}: {cohen_kappa(lab_ok[raters[0]], lab_ok[raters[1]]):.3f}  "
              f"raw agreement {np.mean(lab_ok[raters[0]] == lab_ok[raters[1]]):.1%}")
    lab_ok["gold_label"] = lab_ok[raters[0]]          # adjudication: rater 1 unless an 'adjudicated' column is added later
    if "adjudicated" in key.columns:
        lab_ok["gold_label"] = lab_ok["adjudicated"].where(lab_ok["adjudicated"] != "", lab_ok[raters[0]])
    lab_ok["detector_v1"] = lab_ok.answer.apply(is_roman_urdu).map({1: "Roman Urdu", 0: "English"})
    print("\nDetector v1 vs manual label:\n", pd.crosstab(lab_ok.gold_label, lab_ok.detector_v1))
    def ok(row):
        return row.gold_label == row.expected_reply_language
    lab_ok["lang_ok_manual"] = lab_ok.apply(ok, axis=1).astype(int)
    neutral = lab_ok.gold_label == "Language-neutral"
    out = lab_ok.groupby("source").apply(lambda g: pd.Series({
        "n": len(g), "lang_acc_all": g.lang_ok_manual.mean(),
        "n_neutral": int((g.gold_label == "Language-neutral").sum()),
        "lang_acc_excl_neutral": g[g.gold_label != "Language-neutral"].lang_ok_manual.mean(),
        "urdu_script_present": int((g.gold_label == "Urdu script present").sum())}))
    print("\n", out.round(3)); out.to_csv(od / "language_results.csv"); lab_ok.to_csv(od / "language_labels_merged.csv", index=False)
