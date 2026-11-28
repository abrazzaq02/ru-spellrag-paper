"""Regression tests for the frozen v1 modules.
Every input/expected pair below is copied from the SAVED OUTPUTS of the original
notebooks (commit 5118955) -- no invented data."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from rsr.ru_norm_v1 import normalize, CANON, LEX
from rsr.checker_v1 import check, is_abstain, KEY
from rsr.langdetect_v1 import is_roman_urdu

def test_lexicon_size():                      # paper: 175 entries
    assert len(LEX) == 175 and len(CANON) == 120

def test_normalize_matches_notebook_output():  # fix_rag.ipynb cell 6 output
    assert normalize("exam dny k liye km se km ktni attendance zrori ha") == \
        "exam dene ke liye kam se kam kitni attendance zaroori hai"
    assert normalize("mai apni attndnc kahan chk kr skta hun") == \
        "main apni attendance kahan check kar sakta hun"
    assert normalize("Where can I check my attendance?") == "where can i check my attendance ?"
    assert normalize("Main apni attendance kahan check kar sakta hoon?") == \
        "main apni attendance kahan check kar sakta hoon ?"

def test_checker_on_notebook_answers():        # answers visible in notebook outputs
    assert len(KEY) == 55
    assert check("Q43", "100% fees wapas hoti hai.") == 0          # forbidden 100%
    assert check("Q28", "60% par D grade milta hai.") == 0         # forbidden D grade
    assert check("Q35", "BS first semester ki total fee Rs. 86,000 hai.") == 1
    assert check("Q02", "SAP.") == 1
    assert check("Q06", "Invigilator ko.") == 1
    assert check("Q16", "Mujhe maloom nahi.") == 0
    assert is_abstain("Mujhe is baare mein maloomat nahin.")

def test_known_v1_quirk_curly_apostrophe():
    # AUDIT FINDING I-10: Q07_EN answer_E is "I don’t know." (U+2019).
    # The v1 ABSTAIN regex only matches a straight apostrophe, so it is NOT
    # counted as an abstention (correctness is still 0). Kept as-is in v1.
    assert is_abstain("I don't know.") is True
    assert is_abstain("I don’t know.") is False
    assert check("Q07", "I don’t know.") == 0

def test_langdetect():
    assert is_roman_urdu("30 marks.") == 0
    assert is_roman_urdu("Mid-term 30 marks ka hota hai.") == 1
