"""Stage 2 (street): world generation, the size dial's settle-at-N construction, wording."""
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.ceiling import ceiling_answer  # noqa: E402
from stitch.sat import TruthEngine  # noqa: E402
from stitch.score import score_answer  # noqa: E402
from stitch.street import build_case2, build_haystack, build_needle, iter_items2, make_street_world  # noqa: E402


def test_world_shape_and_descriptions():
    w = make_street_world(3)
    c = w.case
    assert (c.S, c.R, c.T, c.setting) == (30, 12, 20, "street")
    assert len(set(c.attrs)) == 30                      # everyone looks different
    for s in range(c.S):
        for width in (1, 2, 3):
            assert c.descriptions(s, width)
    r, t = c.incident
    assert [s for s in range(c.S) if w.paths[s][t] == r] == [w.culprit]


def test_haystack_settles_exactly_at_n():
    w = make_street_world(5)
    groups, needle, last = build_needle(w, 3, random.Random("t"))
    assert last in needle
    for N in (60, 150):
        fr = build_haystack(w, groups, needle, last, N, random.Random(f"t{N}"))
        assert len(fr) == N
        eng = TruthEngine(w.case)
        for f in fr[:-1]:
            eng.add(f)
        before = eng.truth().culprits
        eng.add(fr[-1])
        after = eng.truth().culprits
        eng.close()
        assert len(before) >= 2 and w.culprit in before and after == [w.culprit]


def test_ceiling_is_perfect_on_street_items():
    c = json.loads(json.dumps(build_case2("dev", 7, 1, sizes=(60,))))
    n = 0
    for it in iter_items2(c):
        sc = score_answer(it["_case"], it["k"], it["snap"], it["_culprit"], it["_statements"],
                          it["_cons"], ceiling_answer(it["prompt"]))
        assert sc["verdict_correct"] and sc["sheet_correct"] == sc["sheet_n"] and sc["account_valid"]
        n += 1
    assert n == 4                                       # N-1 and N, two renderings
    first = next(iter_items2(c, ("formal",)))
    n_abs = sum(f["kind"] == "absence" for f in c["sizes"][0]["fragments"][:first["k"]])
    assert ("NOT at(anyone," in first["prompt"]) == (n_abs > 0)   # compact absences in formal
    assert first["prompt"].startswith("THE STREET")
