"""Retrieval experiments (R3, R2, R1 retrieval part). GPU recommended (Colab T4). NO LLM calls.

Examples
  # paper replication with the original Chroma backend (also checks against ablation_retrieval.csv)
  python scripts/10_retrieval.py --corpus small --queryset original --retrievers bge-m3 --backend chroma --tag replication
  # all new baselines on the 21-passage corpus
  python scripts/10_retrieval.py --corpus small --queryset original --retrievers bge-m3,e5,bm25 --rerank bge-m3:A,bge-m3:C,bge-m3:E
  # larger corpus
  python scripts/10_retrieval.py --corpus large --queryset original --retrievers bge-m3,e5,bm25 --rerank bge-m3:A,bge-m3:E
  # held-out student queries (needs heldout translations from 20_translate.py)
  python scripts/10_retrieval.py --corpus small --queryset heldout --retrievers bge-m3

Reranking query text: original query for A and for fused views D/E; English translation for C.
Outputs: outputs/retrieval/<corpus>__<queryset>[__tag]/{rankings.csv, metrics_per_query.csv, summary.csv, timing.json}"""
import argparse, json, time
import pandas as pd
from _common import ROOT, CFG, P, require, log_run, write_json
from rsr.io_utils import load_kb, load_queries, doc_text
from rsr.pipeline import load_translations, build_views, rank_all, fuse, rankings_frame, metrics_frame
from rsr.retrieval import DenseRetriever, BM25Retriever, Reranker

ap = argparse.ArgumentParser()
ap.add_argument("--corpus", choices=["small", "large"], default="small")
ap.add_argument("--queryset", choices=["original", "heldout"], default="original")
ap.add_argument("--retrievers", default="bge-m3")
ap.add_argument("--backend", choices=["exact", "chroma"], default=CFG["frozen_method"]["dense_backend"])
ap.add_argument("--rerank", default="", help="comma list of retriever:view to rerank, e.g. bge-m3:E")
ap.add_argument("--tag", default="")
a = ap.parse_args()

kb_path = P("kb_small") if a.corpus == "small" else P("kb_large")
q_path = P("queries") if a.queryset == "original" else P("heldout_queries")
tr_path = P("translations_original") if a.queryset == "original" else ROOT / "outputs/translations/heldout.csv"
require(kb_path, q_path)
kb = load_kb(kb_path); ids = [c["chunk_id"] for c in kb]; docs = [doc_text(c) for c in kb]
queries = load_queries(q_path, kb_ids=ids, variants=["EN", "RU_STD", "RU_SHORT", "CM"])
if a.corpus == "large":                      # multi-gold labels replace single gold
    require(P("gold_large"))
    gl = pd.read_csv(P("gold_large"), dtype=str)
    queries["gold_chunk_id"] = queries.qid.map(dict(zip(gl.qid, gl.gold_ids)))
translations = load_translations(tr_path) if tr_path.exists() else None
if translations is None:
    print(f"WARNING: no translations at {tr_path}; views C and E are skipped")
views = build_views(queries, translations)

outdir = ROOT / "outputs/retrieval" / f"{a.corpus}__{a.queryset}{'__' + a.tag if a.tag else ''}"
outdir.mkdir(parents=True, exist_ok=True)
F, B = CFG["frozen_method"], CFG["baselines"]
frames, timing = [], {}
for name in a.retrievers.split(","):
    t0 = time.perf_counter()
    if name == "bge-m3":
        R = DenseRetriever(F["embedding_model"], ids, docs, backend=a.backend)
    elif name == "e5":
        R = DenseRetriever(B["e5"]["model"], ids, docs, B["e5"]["query_prefix"], B["e5"]["passage_prefix"], backend="exact")
    elif name == "bm25":
        R = BM25Retriever(ids, docs, B["bm25"]["k1"], B["bm25"]["b"])
    else:
        raise SystemExit(f"unknown retriever {name}")
    ranks = fuse(rank_all(R, views), views.query_id, F["rrf_k"])
    frames.append(rankings_frame(ranks, name))
    timing[name] = {"load_and_index_s": time.perf_counter() - t0, "index_s": R.index_seconds}
rk = pd.concat(frames, ignore_index=True)

if a.rerank:
    RR = Reranker(B["reranker"]["model"], dict(zip(ids, docs)), B["reranker"]["max_length"])
    vt = views.set_index("query_id")
    extra = []
    for target in a.rerank.split(","):
        ret, view = target.split(":")
        sub = rk[(rk.retriever == ret) & (rk.view == view)]
        for r in sub.itertuples(index=False):
            qtext = vt.loc[r.query_id, "C"] if view == "C" else vt.loc[r.query_id, "A"]
            new, lat = RR.rerank(qtext, r.ranking.split("|"), B["reranker"]["top_n"])
            extra.append({"query_id": r.query_id, "retriever": f"{ret}+rerank", "view": view,
                          "ranking": "|".join(new), "latency_s": lat})
    rk = pd.concat([rk, pd.DataFrame(extra)], ignore_index=True)

rk.to_csv(outdir / "rankings.csv", index=False)
m = metrics_frame(rk, queries)
m.to_csv(outdir / "metrics_per_query.csv", index=False)
summ = m.groupby(["config", "variant"])[["hit@1", "recall@3", "mrr@3"]].mean().unstack("variant")
summ.to_csv(outdir / "summary.csv")
lat = rk.groupby(["retriever", "view"]).latency_s.describe(percentiles=[.5, .9])[["50%", "90%", "mean"]]
timing["per_query_latency_s"] = {f"{i[0]}:{i[1]}": v for i, v in lat.to_dict("index").items()}
write_json(timing, outdir / "timing.json")
log_run(outdir, __file__, a, {"kb_sha_rows": len(kb), "n_queries": len(queries)})
print(m.groupby("config")[["hit@1", "recall@3", "mrr@3"]].mean().round(3))
print("saved to", outdir)
