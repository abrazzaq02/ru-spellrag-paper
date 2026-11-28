"""RU-Norm v1 — frozen copy of the lexicon/normaliser used in the paper."""
# AUTO-EXTRACTED VERBATIM from original/fix_rag.ipynb (commit 5118955), cell 6. DO NOT EDIT.
# Any change must go in a new versioned module (e.g. *_v2.py).
import re

CANON = {
 # function words and common verbs
 "hai": "ha hy h he hae", "hain": "hn hen hein", "kya": "kia ky", "ke": "k kay", "se": "sy sey",
 "mein": "me mn men", "main": "mai", "nahi": "nhi nai nahin nhn", "kab": "kb", "tak": "tk",
 "kar": "kr", "karna": "krna", "karni": "krni", "karne": "krne krny karny", "karwani": "krwani",
 "karun": "krun", "sakta": "skta", "sakte": "skte skty sakty", "sakti": "skti", "hota": "hta",
 "hoti": "hti", "hote": "hte hty hoty", "hone": "hne hny hony", "honge": "hngy hongy hongay",
 "hoga": "hga", "agar": "agr", "aur": "or", "baad": "bd", "bhi": "b bhe", "gaya": "gya", "kam": "km",
 "zyada": "zyda", "kitna": "ktna", "kitni": "ktni", "kitne": "ktny kitny", "par": "pr py",
 "kahan": "khn kahn", "kaunsa": "konsa", "kaunsi": "konsi", "wajah": "wja wjah waja",
 "dobara": "dobra dubara", "pehle": "phle pehly", "liye": "liay lie", "jaye": "jae", "jate": "jaty",
 "lagte": "lgty lagty", "chahiye": "chahye chaiye", "wapas": "wps wapis", "parh": "prh",
 "zaroori": "zrori zruri zaruri zarori zroori", "tareekh": "tarikh tarekh", "aakhri": "akhri",
 "jama": "jma", "dene": "dny", "de": "dy", "le": "ly", "milega": "milyga", "aayen": "aen",
 "saal": "sal", "doosre": "dosry dusry", "teesre": "tisry teesry", "poore": "pory", "banti": "bnti",
 "rehne": "rehny", "bahar": "bhr", "shehar": "shehr", "andar": "andr", "chhor": "chor", "doon": "dun",
 "chhutti": "chuti", "gine": "gny", "ijazat": "ijazt", "baghair": "bgair bghair", "kitaab": "ktab",
 "hissa": "hisa", "naam": "nam", "buri": "bri", "baatein": "batin", "mauqa": "moka mauka",
 "dauran": "doran", "shuru": "shru", "ghante": "ghnty ghanty", "ghalat": "ghlt", "harkat": "hrkt",
 "sazaein": "szain", "paise": "pesy pese", "rishtedar": "rishtydar", "sargarmi": "srgrmi",
 "chanda": "chnda", "hartaal": "hrtal", "kis ko": "kisko",
 # campus / domain abbreviations
 "semester": "smstr smester semstr", "attendance": "attndnc attendnc atendance", "paper": "papr ppr",
 "number": "nmbr numbr", "numbers": "nmbrs", "exam": "exm", "hall": "hal", "card": "crd",
 "download": "downlod", "fees": "fes", "program": "prgrm", "programs": "prgrms",
 "degree": "dgree dgri degri", "hostel": "hostl", "transport": "transprt",
 "registration": "registrtion", "tuition": "tution", "admission": "admsn", "student": "stdnt",
 "students": "stdnts", "withdraw": "withdrw", "cancel": "cancl", "grade": "grd", "term": "trm",
 "check": "chk", "umrah": "umra", "university": "uni", "classes": "clases", "pass": "pas",
}
LEX = {v: c for c, vs in CANON.items() for v in vs.split()}

def normalize(q):
    q = q.lower()
    q = re.sub(r"([a-z])\1{2,}", r"\1", q)            # achaaa -> acha
    toks = re.findall(r"[a-z]+|\d+%?|[^\sa-z\d]", q)
    return " ".join(LEX.get(t, t) for t in toks)
