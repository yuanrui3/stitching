"""Cluster bootstrap over worlds, and the run-level measures."""
from __future__ import annotations

import random
from collections import defaultdict

N_BOOT = 2000
BOOT_SEED = 20261114


def world_of(row: dict) -> str:
    """s1-dev-000002-w2 -> s1-dev-000002 (the three widths of a world share a cluster)."""
    return row["case_id"].rsplit("-w", 1)[0]


def ratio_ci(rows: list[dict], num, den, n_boot: int = N_BOOT, seed: int = BOOT_SEED):
    """sum(num)/sum(den) over rows, with a 95% percentile CI from resampling worlds."""
    by = defaultdict(list)
    for r in rows:
        by[world_of(r)].append(r)
    clusters = [(sum(num(r) for r in rs), sum(den(r) for r in rs)) for rs in by.values()]
    tn, td = sum(c[0] for c in clusters), sum(c[1] for c in clusters)
    if td == 0:
        return None, None, None, 0
    rng = random.Random(seed)
    est = []
    for _ in range(n_boot):
        s = [clusters[rng.randrange(len(clusters))] for _ in clusters]
        d = sum(c[1] for c in s)
        if d:
            est.append(sum(c[0] for c in s) / d)
    est.sort()
    lo, hi = est[int(0.025 * len(est))], est[int(0.975 * len(est)) - 1]
    return tn / td, lo, hi, td


def fmt(ci, pct=True) -> str:
    m, lo, hi, n = ci
    if m is None:
        return "–"
    if pct:
        return f"{100 * m:.0f} [{100 * lo:.0f}–{100 * hi:.0f}]"
    return f"{m:.2f} [{lo:.2f}–{hi:.2f}]"


def snap_lags(rows: list[dict]) -> dict:
    """Per (case, style): the smallest ladder offset >= 0 from which every later verdict is
    correct. Returns {(case_id, style): lag or None (never settles within the ladder)}."""
    by = defaultdict(dict)
    for r in rows:
        by[(r["case_id"], r["style"])][r["offset"]] = r["verdict_correct"]
    out = {}
    for key, pts in by.items():
        post = sorted(o for o in pts if o >= 0)
        lag = None
        for i, o in enumerate(post):
            if all(pts[p] for p in post[i:]):
                lag = o
                break
        out[key] = lag
    return out
