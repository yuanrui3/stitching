"""Gate 2 decision 4: hardened Stage 3 certainty sheets (stitch/sheets.py)."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.fragments import Fragment, compile_all  # noqa: E402
from stitch.liars import build_case3  # noqa: E402
from stitch.sat import Encoder, TruthEngine  # noqa: E402
from stitch.sheets import N_HARD, SHEET_VERSION, hard_atoms, harden, n_hard  # noqa: E402
from stitch.tasks import sample_statements  # noqa: E402
from stitch.world import World  # noqa: E402


def _old_sheet(cj):
    """The sheet as built before hardening, from the same seed."""
    case = World.from_json(cj["world"]).case
    honest = [Fragment.from_json(r) for r in cj["reports"] if r["witness"] not in cj["liars"]]
    eng = TruthEngine(case)
    for f in honest:
        eng.add(f)
    pt = eng.truth()
    eng.close()
    seed, w, n = cj["seed"], cj["width"], cj["n_liars"]
    st = sample_statements(case, honest, pt, random.Random(f"stage3-stmts-{seed}-w{w}-L{n}"))
    return case, honest, st


def test_hardened_sheets_keep_classes_and_open_statements():
    for w, n in ((1, 0), (2, 1), (3, 2)):
        cj = build_case3("dev", 2, w, n)
        assert cj["sheet_version"] == SHEET_VERSION
        case, honest, old = _old_sheet(cj)
        new = [((s, r, t), c) for s, r, t, c in cj["statements"]]
        assert [c for _, c in new] == [c for _, c in old]
        assert [a for a, c in new if c == "O"] == [tuple(a) for a, c in old if c == "O"]
        assert len({a for a, _ in new}) == len(new)
        assert all((r, t) != case.incident for (s, r, t), _ in new)
        hard = hard_atoms(case, compile_all(case, honest), cj["status"])
        # exactly as many hard statements as the case allows, up to N_HARD
        hs = {x for k in hard for x in hard[k]}
        on_old = {tuple(x) for x, _ in old}
        gain = sum(min(len([x for x in hard[k] if x not in on_old]),
                       len([x for x, c in old if c == k and tuple(x) not in hs])) for k in "CI")
        h0 = n_hard(old, hard)
        assert n_hard(new, hard) == (h0 if h0 >= N_HARD else min(N_HARD, h0 + gain))
        # every statement keeps the solver's class
        enc = Encoder(case)
        for (s, r, t), c in new:
            assert cj["status"][enc.x(s, r, t) - 1] == c


def test_harden_is_deterministic_and_idempotent_in_count():
    cj = build_case3("dev", 3, 2, 1)
    case, honest, old = _old_sheet(cj)
    cons = compile_all(case, honest)
    a = harden(case, cons, cj["status"], old, random.Random("x"))
    b = harden(case, cons, cj["status"], old, random.Random("x"))
    assert a == b
    hard = hard_atoms(case, cons, cj["status"])
    again = harden(case, cons, cj["status"], a, random.Random("y"))
    assert n_hard(again, hard) == n_hard(a, hard)
    if n_hard(a, hard) >= N_HARD:
        assert again == a
