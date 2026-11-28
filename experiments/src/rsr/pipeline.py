"""Query views, rankings for all retrievers/views, RRF fusion, contexts for generation."""
from __future__ import annotations
import pandas as pd
from .ru_norm_v1 import normalize
from .retrieval import rrf, retrieval_metrics
from .io_utils import doc_text


def load_translations(path) -> dict:
    """Accepts the original Drive format (query_id,out) or v2 format (query_id,translation)."""
    t = pd.read_csv(path, dtype=str, keep_default_na=False)
    col = "out" if "out" in t.columns else "translation"
    t = t[t[col] != "ERROR"].drop_duplicates("query_id", keep="last")
    return dict(zip(t.query_id, t[col]))


def build_views(queries: pd.DataFrame, translations: dict | None):
    v = pd.DataFrame({"query_id": queries.query_id, "A": queries["query"],
                      "B": queries["query"].apply(normalize)})
    if translations is not None:
        miss = [i for i in queries.query_id if i not in translations]
        if miss:
            raise ValueError(f"{len(miss)} queries have no translation, e.g. {miss[:3]}")
        v["C"] = queries.query_id.map(translations)
    return v


def rank_all(retriever, views: pd.DataFrame, view_names=("A", "B", "C")):
    """Returns {(query_id, view): (ranking, latency)}; identical texts are encoded once."""
    memo, out = {}, {}
    for r in views.itertuples(index=False):
        for vn in view_names:
            if vn not in views.columns:
                continue
            text = getattr(r, vn)
            if text not in memo:
                memo[text] = retriever.rank(text)
            out[(r.query_id, vn)] = memo[text]
    return out


def fuse(ranks: dict, query_ids, k=60):
    """Adds D = RRF(A,B) and E = RRF(A,B,C) exactly as in the paper."""
    for qid in query_ids:
        a, b = ranks[(qid, "A")][0], ranks[(qid, "B")][0]
        ranks[(qid, "D")] = (rrf([a, b], k), 0.0)
        if (qid, "C") in ranks:
            ranks[(qid, "E")] = (rrf([a, b, ranks[(qid, "C")][0]], k), 0.0)
    return ranks


def rankings_frame(ranks: dict, retriever_name: str) -> pd.DataFrame:
    return pd.DataFrame([{"query_id": q, "retriever": retriever_name, "view": v,
                          "ranking": "|".join(r), "latency_s": lat}
                         for (q, v), (r, lat) in ranks.items()])


def metrics_frame(rk: pd.DataFrame, queries: pd.DataFrame, gold_col="gold_chunk_id") -> pd.DataFrame:
    g = dict(zip(queries.query_id, queries[gold_col]))
    meta = queries.set_index("query_id")[["qid", "variant"]]
    rows = []
    for r in rk.itertuples(index=False):
        m = retrieval_metrics(r.ranking.split("|"), g[r.query_id])
        rows.append({"query_id": r.query_id, "config": f"{r.retriever}:{r.view}", **m})
    df = pd.DataFrame(rows).join(meta, on="query_id")
    return df


def contexts(ranking: str, id2chunk: dict, k=3):
    ids = ranking.split("|")[:k]
    return ids, "\n\n".join(doc_text(id2chunk[c]) for c in ids)
