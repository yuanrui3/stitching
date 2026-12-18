"""Give already-built Stage 3 case files the hardened certainty sheet (Gate 2 decision 4).

    python scripts/harden_stage3_sheets.py --split dev
    python scripts/harden_stage3_sheets.py --split test

`scripts/build_stage3.py` now builds hardened sheets directly; this brings files built before
2026-12-18 to the same state, with the same function and seed, so both routes give identical
files. The old sheet is kept as "statements_v1". Files already at the current sheet version
are left alone.
"""
import argparse
import json
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch.fragments import Fragment, compile_all  # noqa: E402
from stitch.liars import harden_sheet  # noqa: E402
from stitch.sheets import SHEET_VERSION, hard_atoms, n_hard  # noqa: E402
from stitch.world import World  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--split", choices=["dev", "test"], required=True)
a = ap.parse_args()

before, after, changed, done = [], [], 0, 0
for p in sorted((ROOT / "data" / "stage3" / a.split).glob("*.json")):
    cj = json.loads(p.read_text())
    if cj.get("sheet_version") == SHEET_VERSION:
        done += 1
        continue
    case = World.from_json(cj["world"]).case
    honest = [Fragment.from_json(r) for r in cj["reports"] if r["witness"] not in cj["liars"]]
    old = [((s, r, t), c) for s, r, t, c in cj["statements"]]
    new = harden_sheet(case, honest, cj["status"], old, cj["seed"], cj["width"], cj["n_liars"])
    hard = hard_atoms(case, compile_all(case, honest), cj["status"])
    before.append(n_hard(old, hard))
    after.append(n_hard(new, hard))
    assert [c for _, c in new] == [c for _, c in old]
    changed += new != old
    cj["statements_v1"] = cj["statements"]
    cj["statements"] = [[*x, c] for x, c in new]
    cj["sheet_version"] = SHEET_VERSION
    p.write_text(json.dumps(cj, separators=(",", ":")))
n = len(before)
print(f"{a.split}: {n} files hardened ({changed} sheets changed), {done} already at {SHEET_VERSION}")
if n:
    print(f"hard settled statements per sheet: mean {statistics.mean(before):.2f} -> {statistics.mean(after):.2f}; "
          f"sheets with at least 4: {sum(x >= 4 for x in before)} -> {sum(x >= 4 for x in after)} of {n}")
