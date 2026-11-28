"""Retrievers. Heavy imports (torch, sentence-transformers, chromadb, rank_bm25) are lazy,
so this module can be imported on a machine without them."""
from __future__ import annotations
import re, time
import numpy as np

TOKEN_RE = re.compile(r"[a-z0-9]+")


def simple_tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(str(text).lower())


def rrf(lists, k=60):
    """Verbatim logic of the original notebook (fix_rag.ipynb cell 10)."""
    score = {}
    for L in lists:
        for i, c in enumerate(L):
            score[c] = score.get(c, 0) + 1 / (k + i + 1)
    return sorted(score, key=lambda c: -score[c])


class DenseRetriever:
    """Full-ranking dense retriever.
    backend="chroma" reproduces the original (ChromaDB, cosine HNSW, in-memory);
    backend="exact" uses brute-force cosine with numpy (identical model, exact search)."""

    def __init__(self, model_name, ids, docs, query_prefix="", passage_prefix="",
                 backend="exact", device=None, batch_size=32):
        from sentence_transformers import SentenceTransformer
        if device is None:
            try:
                import torch
                device = "cuda" if torch.cuda.is_available() else "cpu"
            except Exception:
                device = "cpu"
        self.name, self.ids, self.qp, self.backend = model_name, list(ids), query_prefix, backend
        self.model = SentenceTransformer(model_name, device=device)
        t = time.perf_counter()
        self.E = self.model.encode([passage_prefix + d for d in docs], normalize_embeddings=True,
                                   batch_size=batch_size, show_progress_bar=False)
        self.index_seconds = time.perf_counter() - t
        if backend == "chroma":
            import chromadb
            self.col = chromadb.Client().get_or_create_collection(
                f"c_{abs(hash((model_name, len(ids))))}", metadata={"hnsw:space": "cosine"})
            if self.col.count() == 0:
                self.col.add(ids=self.ids, documents=list(docs), embeddings=self.E.tolist())

    def rank(self, query: str):
        t = time.perf_counter()
        e = self.model.encode([self.qp + query], normalize_embeddings=True, show_progress_bar=False)
        if self.backend == "chroma":
            ranking = self.col.query(query_embeddings=e.tolist(), n_results=len(self.ids))["ids"][0]
        else:
            s = (self.E @ e[0])
            ranking = [self.ids[i] for i in np.argsort(-s, kind="stable")]
        return ranking, time.perf_counter() - t


class BM25Retriever:
    def __init__(self, ids, docs, k1=1.5, b=0.75):
        from rank_bm25 import BM25Okapi
        self.name, self.ids = "bm25", list(ids)
        t = time.perf_counter()
        self.bm = BM25Okapi([simple_tokens(d) for d in docs], k1=k1, b=b)
        self.index_seconds = time.perf_counter() - t

    def rank(self, query: str):
        t = time.perf_counter()
        s = self.bm.get_scores(simple_tokens(query))
        ranking = [self.ids[i] for i in np.argsort(-s, kind="stable")]
        return ranking, time.perf_counter() - t


class Reranker:
    """Cross-encoder reranking of the top-n of an existing ranking; the tail keeps its order."""

    def __init__(self, model_name, id2doc, max_length=512, device=None):
        from sentence_transformers import CrossEncoder
        self.name, self.id2doc = model_name, id2doc
        self.model = CrossEncoder(model_name, max_length=max_length, device=device)

    def rerank(self, query, ranking, top_n=20):
        t = time.perf_counter()
        head, tail = ranking[:top_n], ranking[top_n:]
        s = self.model.predict([(query, self.id2doc[c]) for c in head], show_progress_bar=False)
        head = [head[i] for i in np.argsort(-np.asarray(s), kind="stable")]
        return head + tail, time.perf_counter() - t


# ---------- metrics (single- or multi-gold) ----------
def first_gold_rank(ranking, gold):
    gold = set(gold.split("|")) if isinstance(gold, str) else set(gold)
    for i, c in enumerate(ranking, 1):
        if c in gold:
            return i
    return None


def retrieval_metrics(ranking, gold, ks=(1, 3, 5, 10), mrr_k=3):
    r = first_gold_rank(ranking, gold)
    out = {f"recall@{k}": int(r is not None and r <= k) for k in ks}
    out["hit@1"] = out.pop("recall@1")
    out[f"mrr@{mrr_k}"] = (1 / r) if (r is not None and r <= mrr_k) else 0.0   # paper: MRR over top 3
    out["mrr@10"] = (1 / r) if (r is not None and r <= 10) else 0.0
    out["gold_rank"] = r
    return out
