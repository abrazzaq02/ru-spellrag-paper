"""Word-list Roman Urdu detector used in the paper (threshold 0.12)."""
# AUTO-EXTRACTED VERBATIM from original/fix_rag.ipynb (commit 5118955), cell 14. DO NOT EDIT.
# Any change must go in a new versioned module (e.g. *_v2.py).
import re

RU_WORDS = set("hai hain ha hy ki ka ke ko se sy mein nahi nhi aur ya kya kia bhi jata jati hota hoti sakte skty sakta milegi milta karna krna wapas kitni ktni tak honge hoga aap apko aapko chahiye liye wala jaye".split())
def is_roman_urdu(t):
    w = re.findall(r"[a-zA-Z]+", str(t).lower())
    return int(len(w) > 0 and sum(x in RU_WORDS for x in w) / len(w) >= 0.12)