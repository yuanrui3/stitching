"""Stage 3 (lying witnesses): MaxSAT liar sets against brute force, case construction, scoring."""
import itertools
import json
import pathlib
import random
import sys

from pysat.solvers import Solver

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.fragments import compile_fragment  # noqa: E402
from stitch.liars import (N_WITNESSES, build_case3, ceiling_answer3, false_fragment, is_false,  # noqa: E402
                          iter_items3, min_liar_sets, score_liars)
from stitch.sat import SOLVER, Encoder  # noqa: E402
from stitch.score import score_answer  # noqa: E402
from stitch.world import World, make_world  # noqa: E402


def _consistent(case, cons):
    enc = Encoder(case)
    s = Solver(name=SOLVER, bootstrap_with=enc.background())
    for con in cons:
        for cl in enc.encode(con):
            s.add_clause(cl)
    ok = s.solve()
    s.delete()
    return ok


def _brute_min_sets(case, reports, n):
    for k in range(n + 1):
        found = [frozenset(L) for L in itertools.combinations(range(n), k)
                 if _consistent(case, [c for w, cons in reports if w not in L for c in cons])]
        if found:
            return k, found
    return None, []


def test_maxsat_matches_brute_force_on_random_testimony():
    rng = random.Random(11)
    for seed in range(6):
        w = make_world(900 + seed)
        case = w.case
        from stitch.fragments import true_fragment_pool
        pool = [f for fs in true_fragment_pool(w, 2).values() for f in fs]
        reports = []
        for wit in range(4):
            frs = rng.sample(pool, 4) + ([false_fragment(w, 2, rng)] if rng.random() < 0.5 else [])
            reports += [(wit, compile_fragment(case, f)) for f in frs]
        best, sets = min_liar_sets(case, reports, 4, limit=20)
        k, brute = _brute_min_sets(case, reports, 4)
        assert best == k and sorted(sets, key=sorted) == sorted(brute, key=sorted)


def test_built_cases_are_identifiable_and_lies_are_false():
    for n in (0, 1, 2):
        c = json.loads(json.dumps(build_case3("dev", 4, 2, n)))
        world = World.from_json(c["world"])
        assert len(c["witnesses"]) == N_WITNESSES and len(c["liars"]) == n
        assert c["culprits"] == [c["culprit"]]
        from stitch.fragments import Fragment
        reps = [(r["witness"], Fragment.from_json(r)) for r in c["reports"]]
        for i, (wit, f) in enumerate(reps):
            assert is_false(world, f) == (i in c["lie_indices"])
            assert (wit in c["liars"]) or not is_false(world, f)     # honest witnesses never lie
            ri, ti = world.case.incident
            for con in compile_fragment(world.case, f):
                assert all((r, t) != (ri, ti) for _, lits in con for r, t, _ in lits)
        assert sum(1 for i in c["lie_indices"]) == 2 * n
        for it in iter_items3(c):
            a = ceiling_answer3(it["prompt"])
            sc = score_answer(it["_case"], 1, 1, it["_culprit"], it["_statements"], it["_cons"], a)
            assert sc["verdict_correct"] and sc["sheet_correct"] == sc["sheet_n"] and sc["account_valid"]
            assert score_liars(a, it["_liars"])["liars_exact"]


def test_liar_scoring_separates_size_from_members():
    assert score_liars({"liars": ["A", "B"]}, ["A", "B"])["liars_exact"]
    s = score_liars({"liars": ["A", "C"]}, ["A", "B"])
    assert s["liars_size_right"] and s["liars_wrong_members"] and not s["liars_exact"]
    s = score_liars({"liars": ["A"]}, ["A", "B"])
    assert not s["liars_size_right"] and not s["liars_wrong_members"] and s["liars_missed"] == 1
    s = score_liars({"liars": []}, [])
    assert s["liars_exact"]
    assert not score_liars({"culprit": "x"}, ["A"])["liars_valid"]
