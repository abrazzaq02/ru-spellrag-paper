"""Deterministic key-fact checker used in the paper."""
# AUTO-EXTRACTED VERBATIM from original/fix_rag.ipynb (commit 5118955), cell 14. DO NOT EDIT.
# Any change must go in a new versioned module (e.g. *_v2.py).
import re

ABSTAIN = re.compile(r"maloom|pata nahi|pata nahin|don'?t know|do not know|not in the context|context mein nah|jawab .*nahi? mila", re.I)
NEG = r"\bno\b|\bnot\b|cannot|can't|\bnahi\b|\bnahin\b|\bnahi,|mana\b|prohibit"
YES = r"\byes\b|\bhaan\b|\bhan\b|\bji\b|must|zaroori|compulsory|include|shamil"

KEY = {
 "Q01": [r"75"], "Q02": [r"\bsap\b"], "Q03": [r"75", NEG],
 "Q04": [r"admit", r"photocop|copy"], "Q05": [r"\bsap\b"], "Q06": [r"invigilator"],
 "Q07": [NEG], "Q08": [r"\b5\b", r"\b9\b", r"oct"], "Q09": [r"\b7\b", r"dec"],
 "Q10": [r"120|2 ghant|do ghant"], "Q11": [r"180|3 ghant|teen ghant"],
 "Q12": [r"\b30\b"], "Q13": [r"\b30\b"], "Q14": [r"\b40\b"],
 "Q15": [r"quiz", r"assignment"], "Q16": [NEG], "Q17": [NEG],
 "Q18": [r"death|maut|wafat|intiqal", r"parent|sibling|walid|maa|baap|bhai|beh"],
 "Q19": [r"two weeks|2 weeks|do haft|2 haft"], "Q20": [r"\bone\b|\baik\b|\bek\b|\b1\b"],
 "Q21": [r"summer|winter"], "Q22": [r"summer|winter"], "Q23": [r"10,?000"],
 "Q24": [YES], "Q25": [r"probation", r"fine|jurmana"], "Q26": [r"60"],
 "Q27": [r"1\.70?"], "Q28": [r"\bf\b"], "Q29": [r"53,?500"], "Q30": [r"10,?000"],
 "Q31": [r"7,?000"], "Q32": [r"5,?000"], "Q33": [r"1,?000"], "Q34": [r"1,?500"],
 "Q35": [r"86,?000"], "Q36": [r"507,?000"], "Q37": [r"59,?500"], "Q38": [r"61,?000"],
 "Q39": [r"507,?000|86,?000"], "Q40": [r"266,?000"], "Q41": [r"ceramic", r"tourism"],
 "Q42": [r"100\s*%"], "Q43": [r"(?<!\d)60\s*%"], "Q44": [NEG], "Q45": [YES],
 "Q46": [r"627,?500"], "Q47": [r"\b10\b"], "Q48": [r"5,?000"], "Q49": [r"20,?000"],
 "Q50": [YES], "Q51": [NEG + r"|written|likhit"], "Q52": [NEG],
 "Q53": [NEG + r"|jurm|theft|chori"], "Q54": [NEG], "Q55": [NEG],
}
FORBID = {"Q43": r"100\s*%", "Q28": r"\bd grade milta"}

def is_abstain(ans):
    return bool(ABSTAIN.search(str(ans)))

def check(qid, ans):
    a = str(ans).lower()
    if is_abstain(a) or len(a) > 2000:
        return 0
    if qid in FORBID and re.search(FORBID[qid], a):
        return 0
    return int(all(re.search(p, a, re.I) for p in KEY[qid]))
