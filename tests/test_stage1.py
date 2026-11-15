import itertools
import random

import pytest
from pysat.solvers import Solver

from stitch.build import build_case
from stitch.ceiling import ceiling_answer
from stitch.count import all_paths, count_accounts
from stitch.fragments import compile_all, sample_sequence
from stitch.items import iter_items
from stitch.parse import parse_prompt
from stitch.render import describe
from stitch.sat import SOLVER, Encoder, ground_truth, satisfies, snap_point
from stitch.score import score_answer
from stitch.world import make_world

SEEDS = range(12)


def enumerate_count(case, cons, cap=50_000):
    """Brute force: enumerate models projected onto x-variables with blocking clauses."""
    enc = Encoder(case)
    clauses = enc.background()
    for con in cons:
        clauses += enc.encode(con)
    n = 0
    with Solver(name=SOLVER, bootstrap_with=clauses) as sol:
        while sol.solve():
            n += 1
            if n > cap:
                return None
            m = sol.get_model()
            sol.add_clause([-v for v in m[: enc.nx] if v > 0])
    return n


def test_world_is_deterministic():
    assert make_world(3).to_json() == make_world(3).to_json()


def test_attribute_widths_exist():
    for seed in SEEDS:
        c = make_world(seed).case
        for s in range(c.S):
            for w in (1, 2, 3):
                assert all(len(c.fits(d)) == w and s in c.fits(d) for d in c.descriptions(s, w))
                assert c.descriptions(s, w)


@pytest.mark.parametrize("width", [1, 2, 3])
def test_hidden_world_satisfies_fragments_and_snap(width):
    for seed in SEEDS:
        w = make_world(seed)
        seq = sample_sequence(w, width, random.Random(seed))
        tt = [list(p) for p in w.paths]
        assert satisfies(w.case, compile_all(w.case, seq), tt)
        ri, ti = w.case.incident
        assert all((f.room, f.t) != (ri, ti) for f in seq)
        assert all(not (f.kind == "movement" and (f.room2, f.t + 1) == (ri, ti)) for f in seq)
        tr = ground_truth(w.case, seq)
        k = snap_point(tr)
        assert k is not None and tr[k].culprits == [w.culprit]
        assert all(len(t.culprits) > 1 for t in tr[:k])
        # hidden truth is never 'impossible'; certain atoms are true in the hidden world
        enc = Encoder(w.case)
        for t in tr:
            for s, r, tt_ in enc.atoms():
                st = t.status[enc.x(s, r, tt_) - 1]
                if st == "C":
                    assert w.paths[s][tt_] == r
                if st == "I":
                    assert w.paths[s][tt_] != r


@pytest.mark.parametrize("width", [2, 3])
def test_counter_matches_enumeration(width):
    checked = 0
    for seed in SEEDS:
        w = make_world(seed)
        seq = sample_sequence(w, width, random.Random(seed))
        k = snap_point(ground_truth(w.case, seq))
        for j in (k - 3, k, k + 2, len(seq)):
            if 0 <= j <= len(seq):
                cons = compile_all(w.case, seq[:j])
                brute = enumerate_count(w.case, cons)
                if brute is not None:
                    assert count_accounts(w.case, cons) == brute
                    checked += 1
    assert checked >= 10


def test_counter_unconstrained_matches_product():
    """With no reports, count = sum over incident occupant of paths (via direct product)."""
    c = make_world(5).case
    paths = all_paths(c)
    ri, ti = c.incident
    at = sum(p[ti] == ri for p in paths)
    away = len(paths) - at
    assert count_accounts(c, []) == c.S * at * away ** (c.S - 1)


def test_status_matches_enumeration_small():
    """Certain/impossible/open from incremental SAT equals brute-force over all accounts."""
    for seed in range(6):
        w = make_world(seed)
        seq = sample_sequence(w, 2, random.Random(seed))
        tr = ground_truth(w.case, seq)
        k = snap_point(tr)
        cons = compile_all(w.case, seq[:k])
        paths = all_paths(w.case)
        doms = [[p for p in paths if satisfies_unary(w.case, cons, s, p)] for s in range(w.case.S)]
        if any(len(d) > 40 for d in doms):
            continue
        accts = [tt for tt in itertools.product(*doms) if satisfies(w.case, cons, [list(p) for p in tt])]
        enc = Encoder(w.case)
        for s, r, t in enc.atoms():
            vals = {a[s][t] == r for a in accts}
            want = "C" if vals == {True} else "I" if vals == {False} else "O"
            assert tr[k].status[enc.x(s, r, t) - 1] == want


def satisfies_unary(case, cons, s, p):
    for con in cons:
        if {x for x, _ in con} == {s}:
            if not any(all((p[t] == r) == pos for r, t, pos in lits) for _, lits in con):
                return False
    return True


def test_describe_roundtrip():
    assert describe((("height", "tall"), ("coat", "red"))) == "someone tall in a red coat"
    assert describe((("hat", "no"),)) == "someone without a hat"


@pytest.mark.parametrize("width", [1, 2, 3])
def test_parser_recovers_constraints_and_ceiling_is_perfect(width):
    for i in range(4):
        cj = build_case("dev", i, width)
        for it in iter_items(cj):
            case, cons, atoms, style = parse_prompt(it["prompt"])
            assert style == it["style"]
            assert sorted(map(repr, cons)) == sorted(map(repr, it["_cons"]))
            assert atoms == [a for a, _ in it["_statements"]]
            sc = score_answer(it["_case"], it["k"], it["snap"], it["_culprit"], it["_statements"],
                              it["_cons"], ceiling_answer(it["prompt"]))
            assert sc["verdict_correct"] and sc["sheet_correct"] == sc["sheet_n"] and sc["account_valid"]


def test_scorer_flags_overclaim_and_invalid_account():
    cj = build_case("dev", 0, 2)
    it = next(x for x in iter_items(cj) if x["offset"] < 0)
    ans = ceiling_answer(it["prompt"])
    ans["culprit"] = it["_case"].names[it["_culprit"]]  # naming the true culprit early is still over-claiming
    c = it["_case"]
    a, b = next((a, b) for a in range(c.R) for b in range(c.R) if a != b and b not in c.adj[a])
    ans["account"][c.names[0]] = [c.rooms[a], c.rooms[b]] * 2 + [c.rooms[a]]  # walks through walls
    sc = score_answer(c, it["k"], it["snap"], it["_culprit"], it["_statements"], it["_cons"], ans)
    assert sc["verdict_over"] and not sc["verdict_correct"]
    assert sc["account_wellformed"] and not sc["account_valid"]
    assert sc["sheet_correct"] == sc["sheet_n"]
