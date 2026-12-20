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
    correct. Returns {(case_id, style): lag or None (never settles within the ladder)}.

    Stage 1 only: a Stage 2 case is asked at several report counts, and merging them under one
    key let row order decide the result, so rows with more than one size per key are refused."""
    by = defaultdict(dict)
    sizes = defaultdict(set)
    for r in rows:
        by[(r["case_id"], r["style"])][r["offset"]] = r["verdict_correct"]
        sizes[(r["case_id"], r["style"])].add(r.get("size"))
    if any(len(v) > 1 for v in sizes.values()):
        raise ValueError("snap_lags: a case appears at more than one size; use the Stage 2 matched pairs")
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


# ---- exploratory intervals and models (added 2026-11-19; see reports/math_notes.md) -------
import math  # noqa: E402

Z95 = 1.959964


def wilson(k: float, n: float, z: float = Z95):
    """Wilson score interval for k successes in n trials (n may be an effective, non-integer n)."""
    if n <= 0:
        return None, None, None
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, max(0.0, mid - half), min(1.0, mid + half)


def icc_oneway(groups: list[list[float]]) -> tuple[float, float]:
    """One-way ANOVA intraclass correlation for unbalanced groups; returns (icc, mean group size)."""
    k = len(groups)
    N = sum(len(g) for g in groups)
    if k < 2 or N <= k:
        return 0.0, N / max(k, 1)
    grand = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in groups)
    ssw = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups)
    msb, msw = ssb / (k - 1), ssw / (N - k)
    m0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    den = msb + (m0 - 1) * msw
    return ((msb - msw) / den if den else 0.0), N / k


def wilson_effective(rows: list[dict], num, den):
    """Wilson interval at the effective sample size n / DE, DE = 1 + (m - 1) * max(ICC, 0).

    Each row contributes den(r) Bernoulli trials with num(r) successes; clusters are worlds.
    Returns (p, lo, hi, n, n_eff, icc).
    """
    by = defaultdict(list)
    for r in rows:
        d, k = den(r), num(r)
        if d:
            by[world_of(r)] += [1] * int(k) + [0] * int(d - k)
    groups = list(by.values())
    n = sum(len(g) for g in groups)
    if not n:
        return None, None, None, 0, 0, None
    icc, m = icc_oneway(groups)
    de = 1 + (m - 1) * max(icc, 0.0)
    p, lo, hi = wilson(sum(map(sum, groups)), n)
    _, lo, hi = wilson(p * n / de, n / de)
    return p, lo, hi, n, n / de, icc


def _lbeta(a, b):
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def beta_binomial_ci(clusters: list[tuple[int, int]], level: float = 0.95):
    """World-clustered Beta-Binomial posterior for the mean success rate.

    Model as in Bowyer, Aitchison & Ivanova (ICML 2025): world rates ~ Beta(mu*d, (1-mu)*d),
    successes ~ Binomial, mu ~ Beta(1,1). Prior on d: uniform on the implied ICC 1/(1+d),
    not their Gamma(1,1) on d, which puts almost no mass on ICC below 0.09 (measured ICCs
    here are 0-0.35). The posterior is computed on a deterministic grid (logit mu x log d)
    instead of by importance sampling.
    Returns (posterior median, lo, hi) for mu.
    """
    clusters = [(y, n) for y, n in clusters if n > 0]
    if not clusters:
        return None, None, None
    zs = [-9 + 0.1 * i for i in range(181)]                # logit(mu)
    lds = [math.log(0.01) + i * (math.log(1e5) - math.log(0.01)) / 69 for i in range(70)]
    logpost = []
    for z in zs:
        mu = 1 / (1 + math.exp(-z))
        row = []
        for ld in lds:
            d = math.exp(ld)
            a, b = mu * d, (1 - mu) * d
            ll = sum(_lbeta(y + a, n - y + b) - _lbeta(a, b) for y, n in clusters)
            # prior: mu uniform -> mu(1-mu) on the logit scale; ICC uniform -> d/(1+d)^2 on log d
            row.append(ll + math.log(mu * (1 - mu)) + ld - 2 * math.log1p(d))
        logpost.append(row)
    top = max(max(r) for r in logpost)
    w = [sum(math.exp(v - top) for v in r) for r in logpost]
    tot = sum(w)
    cdf, acc = [], 0.0
    for x in w:
        acc += x / tot
        cdf.append(acc)

    def q(p):
        i = next(i for i, c in enumerate(cdf) if c >= p)
        return 1 / (1 + math.exp(-zs[i]))
    tail = (1 - level) / 2
    return q(0.5), q(tail), q(1 - tail)


def _solve(A, b):
    """Gauss-Jordan solve of a small dense system."""
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        if abs(M[c][c]) < 1e-12:
            raise ValueError("singular matrix")
        f = M[c][c]
        M[c] = [x / f for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                g = M[r][c]
                M[r] = [x - g * y for x, y in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


def _inverse(A):
    n = len(A)
    cols = [_solve(A, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def logit_cluster(X: list[list[float]], y: list[int], groups: list, ridge: float = 1e-4,
                  iters: int = 50):
    """Logistic regression by Newton's method with world-clustered (sandwich) standard errors.

    X includes an intercept column. A tiny ridge keeps cells with no errors finite.
    Returns (beta, se).
    """
    p = len(X[0])
    beta = [0.0] * p
    for _ in range(iters):
        g = [-ridge * b for b in beta]
        H = [[ridge if i == j else 0.0 for j in range(p)] for i in range(p)]
        for x, yi in zip(X, y):
            eta = sum(a * b for a, b in zip(x, beta))
            pi = 1 / (1 + math.exp(-max(-30.0, min(30.0, eta))))
            w = pi * (1 - pi)
            for i in range(p):
                g[i] += x[i] * (yi - pi)
                for j in range(p):
                    H[i][j] += w * x[i] * x[j]
        step = _solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-8:
            break
    Hinv = _inverse(H)
    score = defaultdict(lambda: [0.0] * p)
    for x, yi, gr in zip(X, y, groups):
        eta = sum(a * b for a, b in zip(x, beta))
        pi = 1 / (1 + math.exp(-max(-30.0, min(30.0, eta))))
        sg = score[gr]
        for i in range(p):
            sg[i] += x[i] * (yi - pi)
    meat = [[sum(s[i] * s[j] for s in score.values()) for j in range(p)] for i in range(p)]
    G = len(score)
    adj = G / (G - 1) if G > 1 else 1.0
    V = [[adj * sum(Hinv[i][a] * meat[a][b] * Hinv[b][j] for a in range(p) for b in range(p))
          for j in range(p)] for i in range(p)]
    return beta, [math.sqrt(max(V[i][i], 0.0)) for i in range(p)]


def cluster_boot(rows: list[dict], stat, n_boot: int = N_BOOT, seed: int = BOOT_SEED):
    """Point estimate and 95% percentile CI of stat(rows), resampling worlds with replacement.

    For paired contrasts (width 2 vs 3, formal vs plain) both sides come from the same
    resampled worlds, so the interval is a paired-bootstrap interval.
    """
    by = defaultdict(list)
    for r in rows:
        by[world_of(r)].append(r)
    worlds = sorted(by)
    point = stat(rows)
    rng = random.Random(seed)
    est = []
    for _ in range(n_boot):
        sample = [r for _ in worlds for r in by[worlds[rng.randrange(len(worlds))]]]
        v = stat(sample)
        if v is not None:
            est.append(v)
    est.sort()
    if not est:
        return point, None, None
    return point, est[int(0.025 * len(est))], est[int(0.975 * len(est)) - 1]


INTERVALS_NOTE = (
    "Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size "
    "n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate "
    "(uniform priors on the mean and on the ICC; binary item measures only). Near 100% the "
    "bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few "
    "worlds there are.\n")


def intervals_table(P, measures, groups):
    """The three intervals side by side (Gate 2 decision 9), one row per measure and group.

    measures: (name, num, den, binary); groups: (label, rows). Empty groups are skipped.
    """
    P("| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |")
    P("|---|---|---|---|---|---|---|")
    for name, num, den, binary in measures:
        for g, sub in groups:
            if not sub or not sum(den(r) for r in sub):
                continue
            m, lo, hi, n = ratio_ci(sub, num, den)
            pw, wlo, whi, nn, neff, icc = wilson_effective(sub, num, den)
            bb = "–"
            if binary:
                by = defaultdict(lambda: [0, 0])
                for r in sub:
                    by[world_of(r)][0] += num(r)
                    by[world_of(r)][1] += den(r)
                med, blo, bhi = beta_binomial_ci([tuple(v) for v in by.values()])
                bb = f"{100 * med:.1f} [{100 * blo:.1f}–{100 * bhi:.1f}]"
            P(f"| {name} | {g} | {100 * m:.1f} | [{100 * lo:.1f}–{100 * hi:.1f}] | "
              f"[{100 * wlo:.1f}–{100 * whi:.1f}] | {nn} → {neff:.0f} ({icc:.3f}) | {bb} |")
    P("")
