"""Builds the larger retrieval corpus (R2). Local, no API.
Inputs (you provide):
  data/prospectus/prospectus.pdf  (or prospectus.txt)   full Aror prospectus
  data/prospectus/manual_tables/*.txt                    tables that are images in the PDF, typed by hand
                                                          (first line = title, rest = text)
  data/prospectus/exclude_pages.txt  (optional)          page numbers already covered by the 21 passages,
                                                          one per line or ranges like 12-18, to avoid duplicates
Rule: keep the original 21 passages unchanged (C01..C21); add new chunks P0001.. built by paragraph
packing to chunk_words [min,max] words; stop words-only/very short fragments are merged.
Output: data/derived/corpus_large.json + data/derived/corpus_large_report.md"""
import argparse, json, re
from _common import ROOT, CFG, P, require, write_json
from rsr.io_utils import load_kb

ap = argparse.ArgumentParser(); ap.add_argument("--min-words", type=int); ap.add_argument("--max-words", type=int); a = ap.parse_args()
lo, hi = a.min_words or CFG["corpus_large"]["chunk_words"][0], a.max_words or CFG["corpus_large"]["chunk_words"][1]
pdir = ROOT / "data/prospectus"; require(P("kb_small"))
kb = load_kb(P("kb_small"))
excl = set()
if (pdir / "exclude_pages.txt").exists():
    for t in (pdir / "exclude_pages.txt").read_text().split():
        if "-" in t:
            x, y = map(int, t.split("-")); excl |= set(range(x, y + 1))
        elif t.strip():
            excl.add(int(t))
pages = []
if (pdir / "prospectus.pdf").exists():
    import pdfplumber
    with pdfplumber.open(pdir / "prospectus.pdf") as pdf:
        for i, pg in enumerate(pdf.pages, 1):
            if i not in excl:
                pages.append((i, pg.extract_text() or ""))
elif (pdir / "prospectus.txt").exists():
    pages = [(0, (pdir / "prospectus.txt").read_text(encoding="utf-8"))]
else:
    raise SystemExit("MISSING data/prospectus/prospectus.pdf (or .txt)")
empty = [i for i, t in pages if len(t.split()) < 20]

def paragraphs(text):
    text = re.sub(r"[ \t]+", " ", text)
    return [x.strip() for x in re.split(r"\n\s*\n|\n(?=[A-Z0-9][^\n]{0,80}:?\n)", text) if x.strip()]

new, buf, src = [], [], []
def flush():
    global buf, src
    if buf:
        txt = " ".join(buf).strip()
        if len(txt.split()) >= 15:
            first = re.split(r"(?<=[.:])\s", txt, 1)[0][:80]
            new.append({"chunk_id": f"P{len(new) + 1:04d}", "title": first, "text": txt, "source_pages": sorted(set(src))})
    buf, src = [], []
for pg, text in pages:
    for para in paragraphs(text):
        w = para.split()
        while len(w) > hi:                          # split very long paragraphs
            buf.append(" ".join(w[:hi])); src.append(pg); flush(); w = w[hi:]
        if sum(len(b.split()) for b in buf) + len(w) > hi:
            flush()
        buf.append(" ".join(w)); src.append(pg)
        if sum(len(b.split()) for b in buf) >= lo:
            flush()
flush()
for f in sorted((pdir / "manual_tables").glob("*.txt")) if (pdir / "manual_tables").exists() else []:
    lines = f.read_text(encoding="utf-8").strip().splitlines()
    new.append({"chunk_id": f"T{len(new) + 1:04d}", "title": lines[0].strip(), "text": " ".join(lines[1:]).strip(),
                "source_pages": [], "source_file": f.name})
corpus = [dict(c, origin="original_21") for c in kb] + [dict(c, origin="prospectus") for c in new]
write_json(corpus, P("kb_large"))
n = len(corpus); t_lo, t_hi = CFG["corpus_large"]["target_chunks"]
rep = [f"# Large corpus build report", f"- original passages kept: {len(kb)}", f"- new chunks: {len(new)}",
       f"- total: {n} (target {t_lo}-{t_hi}) -> {'OK' if t_lo <= n <= t_hi else 'OUT OF RANGE: adjust --min-words/--max-words'}",
       f"- chunk words: min {min(len(c['text'].split()) for c in new) if new else 0}, max {max(len(c['text'].split()) for c in new) if new else 0}",
       f"- excluded pages: {sorted(excl)}", f"- pages with <20 words of extractable text (likely images -> type them into manual_tables/): {empty}"]
(ROOT / "data/derived/corpus_large_report.md").write_text("\n".join(rep), encoding="utf-8"); print("\n".join(rep))
