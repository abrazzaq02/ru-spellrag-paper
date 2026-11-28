import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
import numpy as np, pandas as pd
from rsr.stats import mcnemar_exact, cluster_bootstrap, cohen_kappa, fleiss_kappa, norm_edit_distance
from rsr.retrieval import rrf, retrieval_metrics
from rsr.eval_utils import is_abstain_v2

def counts(fixed, broken, n=220):
    a = np.array([0] * fixed + [1] * broken + [1] * (n - fixed - broken)); b = np.array([1] * fixed + [0] * broken + [1] * (n - fixed - broken))
    return a, b

def test_mcnemar_reproduces_paper_pvalues():   # counts as printed in the paper
    assert round(mcnemar_exact(*counts(13, 3))["p_exact"], 3) == 0.021
    assert mcnemar_exact(*counts(11, 0))["p_exact"] < 0.001
    assert round(mcnemar_exact(*counts(9, 0))["p_exact"], 3) == 0.004
    assert round(mcnemar_exact(*counts(9, 2, 55))["p_exact"], 3) == 0.065

def test_cluster_bootstrap_basic():
    df = pd.DataFrame({"qid": np.repeat(np.arange(55), 4), "x": np.tile([1, 1, 0, 1], 55)})
    r = cluster_bootstrap(df, "x", B=2000)
    assert abs(r["point"] - 0.75) < 1e-12 and r["ci_low"] == r["ci_high"] == 0.75   # no between-question variance
    df["x"] = np.repeat(np.arange(55) % 2, 4)
    r = cluster_bootstrap(df, "x", stat="all", B=2000)
    assert r["ci_low"] < r["point"] < r["ci_high"]

def test_agreement():
    assert cohen_kappa(["a", "b", "a"], ["a", "b", "a"]) == 1.0
    assert abs(fleiss_kappa([[1, 1, 1], [0, 0, 0], [1, 1, 1]]) - 1.0) < 1e-12
    assert norm_edit_distance("kitni", "ktni") == 0.2

def test_rrf_and_metrics():
    assert rrf([["a", "b", "c"], ["b", "a", "c"]])[:2] in (["a", "b"], ["b", "a"])
    assert rrf([["a", "b", "c"], ["b", "c", "a"], ["b", "a", "c"]])[0] == "b"
    m = retrieval_metrics(["x", "g", "y"], "g")
    assert m["hit@1"] == 0 and m["recall@3"] == 1 and m["mrr@3"] == 0.5
    m = retrieval_metrics(["x", "y", "z", "g"], "g|q")
    assert m["recall@3"] == 0 and m["mrr@3"] == 0.0 and m["recall@5"] == 1

def test_abstain_v2():
    assert is_abstain_v2("I don’t know.")
