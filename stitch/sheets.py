"""Harder certainty sheets for Stage 3 (Gate 2 decision 4, owner's go-ahead 2026-12-18).

A settled statement is *hard* if unit propagation over the honest reports cannot derive it,
or derives it only in round 4 or later (`stitch.labels.up_depth`), as in
`scripts/sheet_difficulty.py`. `harden` keeps the sheet's length, the class (certain /
impossible / open) at every position, and every open statement. Within each settled class it
swaps statements that are not hard for hard atoms of the same class, until 4 of the sheet's
settled statements are hard or the case has no more. Cases, reports and liar sets are not
touched.
"""
from __future__ import annotations

import random

from .labels import up_depth
from .sat import Encoder

SHEET_VERSION = "hard4"
N_HARD = 4
HARD_DEPTH = 4


def hard_atoms(case, cons, status) -> dict[str, list[tuple[int, int, int]]]:
    """Settled atoms outside the incident cell that are hard, by class ('C' or 'I')."""
    enc = Encoder(case)
    depth = up_depth(case, cons)
    ri, ti = case.incident
    out: dict[str, list] = {"C": [], "I": []}
    for s, r, t in enc.atoms():
        if (r, t) == (ri, ti):
            continue
        st = status[enc.x(s, r, t) - 1]
        if st in "CI":
            d = depth.get(enc.x(s, r, t) * (1 if st == "C" else -1))
            if d is None or d >= HARD_DEPTH:
                out[st].append((s, r, t))
    return out


def n_hard(statements, hard) -> int:
    hs = {a for c in hard for a in hard[c]}
    return sum(1 for a, c in statements if c in "CI" and tuple(a) in hs)


def harden(case, cons, status, statements, rng: random.Random):
    """statements: [((s, r, t), cls)]. Returns the hardened sheet (a new list)."""
    hard = hard_atoms(case, cons, status)
    hard_set = {a for c in hard for a in hard[c]}
    out = [(tuple(a), c) for a, c in statements]
    on_sheet = {a for a, _ in out}
    spare = {c: [a for a in hard[c] if a not in on_sheet] for c in "CI"}
    soft = {c: [i for i, (a, cc) in enumerate(out) if cc == c and a not in hard_set] for c in "CI"}
    for c in "CI":
        rng.shuffle(spare[c])
        rng.shuffle(soft[c])
    have = n_hard(out, hard)
    # alternate between the classes so certain and impossible gain alike; start with the
    # class that has more spare hard atoms (ties: certain)
    order = sorted("CI", key=lambda c: -len(spare[c]))
    while have < N_HARD:
        moved = False
        for c in order:
            if have < N_HARD and spare[c] and soft[c]:
                out[soft[c].pop()] = (spare[c].pop(), c)
                have += 1
                moved = True
        if not moved:
            break
    return out
