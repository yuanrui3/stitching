"""Exploratory Stage 1 layer: labels, extra scores, intervals and the clustered logit."""
import json
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.build import build_case, load_case  # noqa: E402
from stitch.count import count_accounts  # noqa: E402
from stitch.explore import all_open_score, cost_score, matched_pairs, own_account, withdrawals  # noqa: E402
from stitch.fragments import Fragment, compile_all, compile_fragment  # noqa: E402
from stitch.labels import case_labels, level_table, up_depth  # noqa: E402
from stitch.sat import Encoder, TruthEngine  # noqa: E402
from stitch.stats import beta_binomial_ci, icc_oneway, logit_cluster, wilson  # noqa: E402
from stitch.world import make_world  # noqa: E402


def test_wilson_matches_known_values():
    p, lo, hi = wilson(475, 480)
    assert abs(lo - 0.9758) < 1e-3 and abs(hi - 0.9955) < 1e-3
    assert abs(wilson(0, 10)[2] - 0.2775) < 1e-3
    assert abs(wilson(480, 480)[1] - 0.9921) < 1e-3


def test_beta_binomial_tracks_binomial_when_worlds_agree_and_widens_when_they_do_not():
    med, lo, hi = beta_binomial_ci([(24, 48)] * 10)
    assert abs(med - 0.5) < 0.01 and 0.44 < lo < 0.46 and 0.54 < hi < 0.56
    _, lo2, hi2 = beta_binomial_ci([(44, 48), (4, 48)] * 5)      # same mean, very uneven worlds
    assert hi2 - lo2 > 2 * (hi - lo)
    _, lo3, hi3 = beta_binomial_ci([(48, 48)] * 30)
    assert lo3 < 0.99 < hi3 <= 1.0                                  # not the bootstrap's [1, 1]


def test_icc_is_zero_for_identical_groups_and_high_for_separated_ones():
    icc, m = icc_oneway([[1, 0] * 10] * 5)        # no between-group variance: -1/(m-1)
    assert abs(icc + 1 / (m - 1)) < 1e-9
    assert icc_oneway([[1] * 20, [0] * 20, [1] * 20, [0] * 20])[0] > 0.95


def test_clustered_logit_recovers_coefficients():
    rng = random.Random(3)
    X, y, g = [], [], []
    for i in range(4000):
        a, b = float(rng.random() < 0.5), rng.gauss(0, 1)
        eta = -0.5 + 1.2 * a - 0.8 * b
        X.append([1.0, a, b])
        y.append(int(rng.random() < 1 / (1 + math.exp(-eta))))
        g.append(i // 40)
    beta, se = logit_cluster(X, y, g)
    for est, true, s in zip(beta, (-0.5, 1.2, -0.8), se):
        assert abs(est - true) < 4 * s


def test_cost_score_and_all_open_baseline():
    pairs = "CC" "II" "OO" "OC" "CO" "CI" "O-"          # right, right, right, over, under, flip, missing
    assert abs(cost_score(pairs, 1) - (3 - 1 - 1) / 7) < 1e-12
    assert abs(cost_score(pairs, 2) - (3 - 2 - 2) / 7) < 1e-12
    assert abs(all_open_score(pairs) - 3 / 7) < 1e-12


def test_withdrawals_and_matched_pairs():
    rows = [{"case_id": "c-w1", "style": "plain", "width": 1, "offset": o, "verdict": v,
             "verdict_correct": ok}
            for o, v, ok in ((-3, "Arlo", False), (-1, "undetermined", True), (0, "Arlo", True),
                             (1, "Bexa", False))]
    assert withdrawals(rows)[("c-w1", "plain")] == 2 + 1     # Arlo at -3 then not at -1, 1; Arlo at 0 then not at 1
    (m,) = matched_pairs(rows)
    assert m["first"] and m["second"] and m["both"]


def test_own_account_flags_self_contradiction():
    w = make_world(3)
    case = w.case
    ri, ti = case.incident
    acc = {case.names[s]: [case.rooms[r] for r in w.paths[s]] for s in range(case.S)}
    s0, r0, t0 = 0, w.paths[0][1], 1
    stmts = [[s0, r0, t0, "C"], [s0, (r0 + 1) % case.R, t0, "I"]]
    good = {"culprit": case.names[w.culprit], "statements": {"S1": "certain", "S2": "impossible"},
            "account": acc}
    out = own_account(case, json.dumps(good), stmts)
    assert out["own_checked"] and out["own_sheet_contra"] == 0 and not out["own_verdict_contra"]
    bad = dict(good, statements={"S1": "impossible", "S2": "impossible"},
               culprit=case.names[(w.culprit + 1) % case.S])
    out = own_account(case, json.dumps(bad), stmts)
    assert out["own_sheet_contra"] == 1 and out["own_verdict_contra"]


def test_up_depth_and_levels_on_a_unit_fact():
    w = make_world(5)
    case = w.case
    enc = Encoder(case)
    s, t = 0, 2
    r = w.paths[s][t]
    if (r, t) == case.incident:
        s = 1
        r = w.paths[s][t]
    cons = compile_fragment(case, Fragment("alibi", t, r, who=s))
    dep = up_depth(case, cons)
    assert dep[enc.x(s, r, t)] == 0
    other = next(x for x in range(case.R) if x != r)
    assert dep[-enc.x(s, other, t)] == 1                    # one round through at-most-one
    lv = level_table(case, cons, [enc.x(s, r, t), -enc.x(s, other, t)])
    assert lv == {enc.x(s, r, t): 0, -enc.x(s, other, t): 0}


def test_case_labels_are_consistent_with_the_solver():
    cj = json.loads(json.dumps(build_case("dev", 2, 2)))
    rows = case_labels(cj)
    world, frags = load_case(cj)
    case = world.case
    assert len(rows) == len(cj["points"])
    for row, p in zip(rows, cj["points"]):
        assert row["snap_by"] in ("single", "combination")
        if len(p["culprits"]) > 1:
            assert abs(sum(row["posterior"].values()) - 1) < 1e-9
            assert set(row["posterior"]) == {case.names[s] for s in p["culprits"]}
        else:
            assert row["culprit_level"] in (0, 1, 2)
        for st, (s_, r, t, c) in zip(row["statements"], p["statements"]):
            assert st["cls"] == c
            if c == "O":
                assert 0 < st["p_true"] < 1
            else:
                assert st["level"] in (0, 1, 2)
