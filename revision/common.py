"""Shared settings and functions for the Paper 1 revision notebooks (P1_R*).

Everything here is copied from the published notebooks (03, 05, 08) so that the revision analyses use
exactly the settings of the paper. Run the notebooks from the working folder (the one that holds data/ and
results/), with this file in revision/common.py.
"""
import itertools
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binom
from sklearn.ensemble import RandomForestClassifier

# ---- paths ----
PROC = Path("data/processed")
B03 = Path("results/03_boruta_decision")          # candidates (prefilter_fold{f}.npy) and runs of the depth grid
B05 = Path("results/05_quality_aware")
B06 = Path("results/06_final_test")

# ---- published settings (notebooks 03 and 05) ----
REPEAT = 0                      # CV repeat used for all development experiments
PREFILTER, MIN_EXPRESSED, MIN_PER_CAT = 3000, 20, 50
N_TREES, MAX_ITER, ALPHA = 300, 50, 0.05
SEEDS = [0, 1, 2]
TOP_K = 500                     # size-matched comparison of rankings
K_LIST = [50, 100, 200, 500, 1000]
THRESH_EXPR = np.log2(1 + 1)    # TPM > 1 on the log2(TPM + 1) scale
GAP_MARGIN = 0.05               # the paper's margin for a depth effect
N_BOOT = 2000                   # bootstrap resamples for all revision CIs
N_PARALLEL, THREADS = 15, 3     # 45 of 47 cores


def load_cohort():
    """Development samples, labels and the five training/validation folds of CV repeat 0 (as notebook 03)."""
    samples = pd.read_csv(PROC / "tumour_samples.csv")
    splits = pd.read_csv(PROC / "splits.csv")
    genes = pd.read_csv(PROC / "genes.csv")
    keep = (~samples["exclude"]) & (samples["set"] == "dev")
    row_of = dict(zip(samples["aliquot"], samples.index))
    y_all = samples["label"].to_numpy()
    dev_rows = np.array(sorted(samples.index[keep]))
    s = splits[(splits["set"] == "dev") & (splits["repeat"] == REPEAT)]
    train_rows, val_rows = [], []
    for f in range(s["fold"].max() + 1):
        val = {row_of[a] for a in s.loc[s["fold"] == f, "aliquot"]}
        train_rows.append(np.array([r for r in dev_rows if r not in val]))
        val_rows.append(np.array([r for r in dev_rows if r in val]))   # dev samples only, as notebooks 03-05
    return samples, genes, y_all, train_rows, val_rows


def bh_reject(p, alpha):
    """Benjamini-Hochberg: boolean mask of rejected nulls (notebook 03)."""
    n = len(p)
    if n == 0:
        return np.zeros(0, bool)
    order = np.argsort(p)
    passed = p[order] <= alpha * np.arange(1, n + 1) / n
    k = np.max(np.where(passed)[0]) + 1 if passed.any() else 0
    out = np.zeros(n, bool)
    out[order[:k]] = True
    return out


def boruta(X, y, depth, seed, n_trees=N_TREES, max_iter=MAX_ITER, alpha=ALPHA, threads=THREADS,
           checkpoints=(), rf_kwargs=None):
    """Boruta exactly as notebook 03, with two additions that do not change its result:
    checkpoints: iterations at which the state is recorded (decision, hit rate, mean importance);
    rf_kwargs:   extra RandomForestClassifier settings (e.g. min_samples_leaf), default none.
    With the same seed, the first 50 iterations are identical to the published 50-iteration run.
    Returns decision (1 confirmed, 0 tentative, -1 rejected), hit rate, mean importance, iterations, snapshots."""
    rng = np.random.default_rng(seed)
    n = X.shape[1]
    decision = np.zeros(n, int)
    hits, rounds, imp_sum = np.zeros(n), np.zeros(n), np.zeros(n)
    snaps, it = {}, 0
    for it in range(1, max_iter + 1):
        if not (decision == 0).any():
            it -= 1
            break
        active = np.where(decision >= 0)[0]
        Xa = X[:, active]
        shadow = rng.permuted(Xa, axis=0)
        rf = RandomForestClassifier(n_estimators=n_trees, max_depth=depth, class_weight="balanced",
                                    n_jobs=threads, random_state=int(rng.integers(2**31 - 1)),
                                    **(rf_kwargs or {}))
        rf.fit(np.hstack([Xa, shadow]), y)
        imp = rf.feature_importances_
        real, shadow_max = imp[:len(active)], imp[len(active):].max()
        hits[active] += real > shadow_max
        rounds[active] += 1
        imp_sum[active] += real
        tent = np.where(decision == 0)[0]
        p_conf = binom.sf(hits[tent] - 1, it, 0.5)
        p_rej = binom.cdf(hits[tent], it, 0.5)
        decision[tent[bh_reject(p_conf, alpha) & (p_conf <= alpha / it)]] = 1
        decision[tent[bh_reject(p_rej, alpha) & (p_rej <= alpha / it)]] = -1
        if it in checkpoints:
            r = np.maximum(rounds, 1)
            snaps[it] = (decision.copy(), hits / r, imp_sum / r)
    r = np.maximum(rounds, 1)
    final = (decision, hits / r, imp_sum / r)
    for c in checkpoints:                  # a run that stopped early keeps its final state at later checkpoints
        snaps.setdefault(c, tuple(a.copy() for a in final))
    return decision, hits / r, imp_sum / r, it, snaps


def ranking(decision, hit_rate, mean_imp, genes):
    """Single-run ranking: confirmed first, then hit rate, then mean importance (notebook 03)."""
    return genes[np.lexsort((-mean_imp, -hit_rate, -decision))]


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 1.0


def nogueira(selections, p):
    """Nogueira stability index for a list of gene-index sets (notebook 03)."""
    Z = np.zeros((len(selections), p), bool)
    for i, sel in enumerate(selections):
        Z[i, list(sel)] = True
    k_bar = Z.sum(axis=1).mean()
    return 1 - Z.var(axis=0, ddof=1).mean() / ((k_bar / p) * (1 - k_bar / p))


def gap_parts(tops_d, tops_unl, seeds=SEEDS):
    """For one fold: seed-to-seed Jaccards at depth d, and depth-d vs unlimited Jaccards for different seeds
    (the published depth-gap definition: gap = mean(seed) - mean(cross))."""
    seed_j = [jaccard(tops_d[a], tops_d[b]) for a, b in itertools.combinations(seeds, 2)]
    cross_j = [jaccard(tops_d[a], tops_unl[b]) for a in seeds for b in seeds if a != b]
    return seed_j, cross_j


def gap_ci(parts_by_fold, n_boot=N_BOOT, seed=0):
    """Depth gap with a cluster-bootstrap 95% CI: folds resampled with replacement, then the seed pairs within
    each resampled fold. parts_by_fold: list of (seed_j list, cross_j list), one per fold."""
    gap = np.mean([np.mean(s) for s, _ in parts_by_fold]) - np.mean([np.mean(c) for _, c in parts_by_fold])
    rng = np.random.default_rng(seed)
    F = len(parts_by_fold)
    boots = []
    for _ in range(n_boot):
        pick = rng.integers(F, size=F)
        s_m, c_m = [], []
        for f in pick:
            s, c = parts_by_fold[f]
            s_m.append(np.mean(rng.choice(s, size=len(s))))
            c_m.append(np.mean(rng.choice(c, size=len(c))))
        boots.append(np.mean(s_m) - np.mean(c_m))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(gap), float(lo), float(hi)


def make_logger(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    def log(msg):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
        print(line, flush=True)
        with open(path, "a") as fh:
            fh.write(line + "\n")
    return log
