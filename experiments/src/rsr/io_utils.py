"""Paths, config, loading and validation of project data. No network, no API."""
from __future__ import annotations
import hashlib, json, os, pathlib, platform, subprocess, sys, datetime as dt
import pandas as pd

ROOT = pathlib.Path(os.environ.get("RSR_ROOT", pathlib.Path(__file__).resolve().parents[2]))
VARIANTS = ["EN", "RU_STD", "RU_SHORT", "CM"]
QUERY_COLS = ["query_id", "qid", "variant", "query", "gold_chunk_id", "gold_answer",
              "category", "expected_reply_language"]


def p(*parts) -> pathlib.Path:
    return ROOT.joinpath(*parts)


def load_config(path=None) -> dict:
    import yaml
    with open(path or p("config", "config.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def doc_text(chunk: dict) -> str:
    """Exactly as in the original notebooks: f"{title}. {text}"."""
    return f"{chunk['title']}. {chunk['text']}"


class ValidationError(Exception):
    pass


def load_kb(path) -> list[dict]:
    kb = json.load(open(path, encoding="utf-8"))
    errs = []
    if not isinstance(kb, list):
        raise ValidationError("knowledge base must be a JSON list")
    ids = [c.get("chunk_id") for c in kb]
    for i, c in enumerate(kb):
        for k in ("chunk_id", "title", "text"):
            if not str(c.get(k, "")).strip():
                errs.append(f"chunk #{i}: missing/empty '{k}'")
    dup = sorted({x for x in ids if ids.count(x) > 1})
    if dup:
        errs.append(f"duplicate chunk_id: {dup}")
    if errs:
        raise ValidationError("; ".join(errs))
    return kb


def load_queries(path, kb_ids=None, expect_rows=None, variants=VARIANTS) -> pd.DataFrame:
    q = pd.read_csv(path, dtype=str, keep_default_na=False)
    errs = []
    miss = [c for c in QUERY_COLS if c not in q.columns]
    if miss:
        raise ValidationError(f"missing columns {miss}")
    if expect_rows and len(q) != expect_rows:
        errs.append(f"expected {expect_rows} rows, found {len(q)}")
    if q.query_id.duplicated().any():
        errs.append(f"duplicate query_id: {q[q.query_id.duplicated()].query_id.tolist()[:5]}")
    bad = sorted(set(q.variant) - set(variants))
    if bad:
        errs.append(f"unknown variants {bad}")
    if (q["query"].str.strip() == "").any():
        errs.append("empty query text")
    if kb_ids is not None:
        gold = set()
        for g in q.gold_chunk_id:
            gold |= set(g.split("|"))
        unk = sorted(gold - set(kb_ids))
        if unk:
            errs.append(f"gold_chunk_id not in KB: {unk}")
    # each qid should have the same gold + answer across its forms
    g = q.groupby("qid")[["gold_chunk_id", "gold_answer"]].nunique()
    incons = g[(g > 1).any(axis=1)].index.tolist()
    if incons:
        errs.append(f"qids with inconsistent gold across forms: {incons}")
    if errs:
        raise ValidationError("; ".join(errs))
    return q


def env_snapshot() -> dict:
    snap = {"time_utc": now_utc(), "python": sys.version, "platform": platform.platform()}
    try:
        snap["pip_freeze"] = subprocess.run([sys.executable, "-m", "pip", "freeze"],
                                            capture_output=True, text=True, timeout=120).stdout.splitlines()
    except Exception as e:  # pragma: no cover
        snap["pip_freeze_error"] = str(e)
    try:
        import torch
        snap["cuda"] = torch.cuda.is_available()
        snap["gpu"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except Exception:
        snap["cuda"] = None
    return snap


def write_json(obj, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def refuse_overwrite(path):
    """Protects files under data/original* from being written."""
    path = pathlib.Path(path).resolve()
    for prot in (p("data", "original"), p("data", "original_outputs"), p("original")):
        if str(path).startswith(str(prot.resolve())):
            raise PermissionError(f"refusing to write into protected folder: {path}")
