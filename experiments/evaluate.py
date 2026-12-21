import numpy as np


def brier_each(p, y):
    p, y = np.asarray(p, float), np.asarray(y, float)
    return (p - y) ** 2


def brier(p, y):
    return float(brier_each(p, y).mean())


def accuracy(p, y):
    p, y = np.asarray(p, float), np.asarray(y, float)
    correct = np.where(p > 0.5, y == 1, np.where(p < 0.5, y == 0, False))
    return float(correct.mean())


def abstain_rate(p):
    return float((np.asarray(p, float) == 0.5).mean())


def paired_diff_ci(p_base, p_ftsm, y, n_boot=2000, seed=0):

    d = brier_each(p_base, y) - brier_each(p_ftsm, y)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(d.mean()), float(lo), float(hi)


def calibration(p, y, bins=10):

    p, y = np.asarray(p, float), np.asarray(y, float)
    conf = np.maximum(p, 1 - p)
    hit = np.where(p >= 0.5, y == 1, y == 0).astype(float)
    edges = np.linspace(0.5, 1.0, bins // 2 + 1)
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf >= lo) & ((conf < hi) | (hi == 1.0))
        if m.any():
            rows.append((lo, hi, int(m.sum()), float(conf[m].mean()), float(hit[m].mean())))
    return rows