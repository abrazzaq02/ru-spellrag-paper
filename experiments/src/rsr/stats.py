"""Statistics: question-level (cluster) bootstrap, exact McNemar, agreement coefficients."""
from __future__ import annotations
import numpy as np
import pandas as pd


def cluster_bootstrap(df, value, group="qid", B=10000, seed=20261127, alpha=0.05, stat="mean"):
    """Resample whole questions (all 4 forms together) with replacement.
    stat="mean": mean of `value` over rows. stat="all": share of groups whose rows are all 1 (SCS)."""
    rng = np.random.default_rng(seed)
    g = df.assign(_v=df[value].astype(float)).groupby(group)["_v"]
    groups = g.size().index
    if stat == "all":
        per_g = g.min().to_numpy()
        point = per_g.mean()
        boots = per_g[rng.integers(0, len(groups), (B, len(groups)))].mean(axis=1)
    else:
        sums, cnts = g.sum().to_numpy(), g.size().to_numpy()
        point = sums.sum() / cnts.sum()
        draw = rng.integers(0, len(groups), (B, len(groups)))
        boots = sums[draw].sum(axis=1) / cnts[draw].sum(axis=1)
    lo, hi = np.quantile(boots, [alpha / 2, 1 - alpha / 2])
    return {"point": float(point), "ci_low": float(lo), "ci_high": float(hi), "B": B, "seed": seed,
            "n_groups": int(len(groups)), "n_rows": int(len(df))}


def paired_cluster_bootstrap(df, a, b, group="qid", B=10000, seed=20261127, alpha=0.05):
    """CI for mean(b) - mean(a) on the same rows, resampling questions."""
    d = df.assign(_diff=df[b].astype(float) - df[a].astype(float))
    return cluster_bootstrap(d, "_diff", group, B, seed, alpha)


def mcnemar_exact(a, b):
    """a, b: 0/1 arrays for the same items. Returns counts and exact two-sided p."""
    from scipy.stats import binomtest
    a, b = np.asarray(a, int), np.asarray(b, int)
    fixed = int(((a == 0) & (b == 1)).sum())
    broken = int(((a == 1) & (b == 0)).sum())
    n = fixed + broken
    p = 1.0 if n == 0 else binomtest(min(fixed, broken), n, 0.5).pvalue
    return {"fixed (0->1)": fixed, "broken (1->0)": broken, "p_exact": float(p)}


def cohen_kappa(x, y):
    x, y = pd.Series(x).astype(str).values, pd.Series(y).astype(str).values
    cats = sorted(set(x) | set(y))
    po = float(np.mean(x == y))
    pe = sum(np.mean(x == c) * np.mean(y == c) for c in cats)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def fleiss_kappa(table):
    """table: items x raters matrix of category labels."""
    M = pd.DataFrame(table).astype(str)
    cats = sorted(set(M.values.ravel()))
    n = M.shape[1]
    counts = np.stack([(M.values == c).sum(axis=1) for c in cats], axis=1)
    P_i = ((counts * (counts - 1)).sum(axis=1)) / (n * (n - 1))
    p_j = counts.sum(axis=0) / counts.sum()
    Pe = (p_j ** 2).sum()
    return float("nan") if Pe == 1 else float((P_i.mean() - Pe) / (1 - Pe))


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def norm_edit_distance(a, b):
    a, b = str(a).lower().strip(), str(b).lower().strip()
    return levenshtein(a, b) / max(len(a), len(b), 1)
