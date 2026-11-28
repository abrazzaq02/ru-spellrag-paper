"""Answer evaluation wrappers. v1 = exactly the paper's checker/detector (frozen modules).
v2 additions are reported in SEPARATE columns and never replace v1 numbers."""
from __future__ import annotations
import re
import pandas as pd
from .checker_v1 import check as check_v1, is_abstain as is_abstain_v1
from .langdetect_v1 import is_roman_urdu as is_roman_urdu_v1

APOS = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "′": "'"})
URDU_SCRIPT = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
LANG_LABELS = ["English", "Roman Urdu", "Mixed", "Urdu script present", "Language-neutral", "Error/empty"]


def is_abstain_v2(ans) -> bool:
    """v2: same regex as v1 after normalising curly apostrophes (audit finding I-10)."""
    return is_abstain_v1(str(ans).translate(APOS))


def has_urdu_script(ans) -> bool:
    return bool(URDU_SCRIPT.search(str(ans)))


def evaluate_answers(df, answer_col="answer", qid_col="qid", expected_col="expected_reply_language"):
    out = df.copy()
    out["correct_v1"] = [check_v1(q, a) for q, a in zip(out[qid_col], out[answer_col])]
    out["abstain_v1"] = out[answer_col].apply(is_abstain_v1).astype(int)
    out["abstain_v2"] = out[answer_col].apply(is_abstain_v2).astype(int)
    out["reply_roman_urdu_v1"] = out[answer_col].apply(is_roman_urdu_v1)
    out["lang_ok_v1"] = [int(r == (e == "Roman Urdu")) for r, e in
                         zip(out["reply_roman_urdu_v1"], out[expected_col])]
    out["urdu_script_present"] = out[answer_col].apply(has_urdu_script).astype(int)
    return out


def scs(df, correct_col, qid_col="qid"):
    """Spelling Consistency Score: share of questions correct in ALL forms present."""
    return float(df.groupby(qid_col)[correct_col].min().mean())
