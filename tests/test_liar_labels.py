"""Stage 3 witness-conflict labels and the extended liar scorer."""
import itertools
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.liar_labels import (WitnessOracle, case_labels3, case_reports,  # noqa: E402
                                minimal_inconsistent_sets, min_hitting_sets, repair_valid)
from stitch.liars import build_case3, score_liars  # noqa: E402


def test_min_hitting_sets():
    fam = [frozenset({0, 1}), frozenset({0, 2}), frozenset({3})]
    assert min_hitting_sets(fam, 4) == [frozenset({0, 3})]
    assert min_hitting_sets([], 4) == [frozenset()]
    assert sorted(min_hitting_sets([frozenset({1, 2})], 3), key=sorted) == [frozenset({1}), frozenset({2})]


def test_labels_match_their_definitions():
    for n_liars in (0, 1, 2):
        cj = json.loads(json.dumps(build_case3("dev", 1, 2, n_liars)))
        W = case_labels3(cj)
        case, reps = case_reports(cj)
        n = len(cj["witnesses"])
        orc = WitnessOracle(case, reps, n)
        mis = minimal_inconsistent_sets(orc)
        # every inconsistent set contains an MIS, every consistent set contains none
        for k in range(n + 1):
            for X in itertools.combinations(range(n), k):
                assert orc.consistent(X) == (not any(M <= set(X) for M in mis))
        orc.close()
        assert abs(sum(W["blame"]) - len(mis)) < 1e-9          # each MIS shares one unit of blame
        liars = set(cj["liars"])
        assert set(W["self_refuting"]) <= liars                 # honest witnesses never contradict themselves
        if n_liars == 0:
            assert W["route"] == "none" and W["mis"] == []
        for a, rho in W["rho"].items():
            assert rho is None or rho >= 2                      # necessary condition of the theorem
        # the unique minimum hitting set of all MISes is the true liar set
        assert min_hitting_sets([frozenset(M) for M in W["mis"]], n) == [frozenset(liars)]


def test_score_liars_repair_and_size():
    cj = json.loads(json.dumps(build_case3("dev", 3, 1, 2)))
    case, reps = case_reports(cj)
    wit = cj["witnesses"]
    true = [wit[i] for i in cj["liars"]]
    honest = [w for i, w in enumerate(wit) if i not in cj["liars"]]
    s = score_liars({"liars": [x.upper() for x in true]}, true, wit, reps, case)
    assert s["liars_exact"] and s["liars_repair_valid"] and s["liars_unknown"] == 0
    s = score_liars({"liars": []}, true, wit, reps, case)
    assert s["liars_too_few"] and not s["liars_repair_valid"]
    s = score_liars({"liars": true + [honest[0]]}, true, wit, reps, case)
    assert s["liars_too_many"] and s["liars_repair_valid"] and s["liars_false_accusations"] == 1
    s = score_liars({"liars": [true[0], "Nobody"]}, true, wit, reps, case)
    assert s["liars_unknown"] == 1 and s["liars_wrong_members"] and not s["liars_repair_valid"]
    assert repair_valid(case, reps, len(wit), cj["liars"])
