"""Build Stage 1 case files: world + fragment list + solver truth at ladder points.

One world per seed; the same world is used at every erasure width (paired
design). Splits use disjoint seed ranges so test worlds are never seen during
prompt development.
"""
from __future__ import annotations

import math
import random

from .count import count_accounts
from .fragments import Fragment, compile_all, sample_sequence
from .sat import Encoder, ground_truth, snap_point
from .tasks import sample_statements
from .world import Case, World, make_world

SPLIT_SEED_BASE = {"dev": 0, "test": 100_000}
WIDTHS = (1, 2, 3)
LADDER = (-12, -6, -3, -1, 0, 1, 3, 8)  # offsets from the snap point k*


def case_id(split: str, seed: int, width: int) -> str:
    return f"s1-{split}-{seed:06d}-w{width}"


def build_case(split: str, index: int, width: int, ladder=LADDER) -> dict:
    seed = SPLIT_SEED_BASE[split] + index
    world = make_world(seed)
    case = world.case
    rng = random.Random(f"stage1-frags-{seed}-w{width}")
    seq = sample_sequence(world, width, rng)
    n_pool = len(seq)
    truths = ground_truth(case, seq)
    snap = snap_point(truths)
    assert snap is not None and truths[snap].culprits == [world.culprit]
    need = snap + max(ladder)
    if need > len(seq):  # extend with repeat reports; prefixes up to n_pool are unchanged
        rng = random.Random(f"stage1-frags-{seed}-w{width}")
        seq = sample_sequence(world, width, rng, min_len=need)
        truths = ground_truth(case, seq)
        assert snap_point(truths) == snap
    points = []
    for d in ladder:
        k = snap + d
        if k < 1 or k > len(seq):
            continue
        pt = truths[k]
        n_acc = count_accounts(case, compile_all(case, seq[:k]))
        st = sample_statements(case, seq[:k], pt, random.Random(f"stage1-stmts-{seed}-w{width}-k{k}"))
        points.append({
            "k": k, "offset": d, "culprits": pt.culprits, "status": pt.status,
            "n_accounts": n_acc, "log2_accounts": math.log2(n_acc),
            "statements": [[*a, c] for a, c in st],
        })
    return {
        "id": case_id(split, seed, width), "stage": 1, "split": split, "seed": seed,
        "width": width, "world": world.to_json(), "culprit": world.culprit,
        "fragments": [f.to_json() for f in seq], "n_pool": n_pool, "snap": snap,
        "points": points,
    }


def load_case(d: dict):
    world = World.from_json(d["world"])
    frags = [Fragment.from_json(f) for f in d["fragments"]]
    return world, frags
