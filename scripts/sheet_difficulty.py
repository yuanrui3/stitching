"""Are there enough hard sheet statements in Stages 2 and 3 for Gate 2 decision 4? (CPU only)

    python scripts/sheet_difficulty.py      # writes reports/sheet_difficulty.md

Decision 4 would require at least 4 of a sheet's 8 settled statements to be "hard": not
derivable by unit propagation (UP) at all, or derived only after at least 4 UP rounds. This
counts, per item, how many settled atoms (outside the incident cell) are hard, and how many of
the current sheet's settled statements are. Stage 3 uses all test cases. Stage 2 uses every test
world at 100 and 300 reports, point N (settled): a 30-person world has 7,200 atoms, and UP depth
is computed in Python, so the larger sizes are left out.
"""
import json
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch.fragments import Fragment, compile_all  # noqa: E402
from stitch.labels import up_depth  # noqa: E402
from stitch.sat import Encoder  # noqa: E402
from stitch.world import World  # noqa: E402


def hard_counts(case, cons, status, statements):
    enc = Encoder(case)
    depth = up_depth(case, cons)
    ri, ti = case.incident
    pool = 0
    for s, r, t in enc.atoms():
        if (r, t) == (ri, ti):
            continue
        st = status[enc.x(s, r, t) - 1]
        if st in "CI":
            lit = enc.x(s, r, t) * (1 if st == "C" else -1)
            d = depth.get(lit)
            pool += d is None or d >= 4
    sheet = 0
    settled = 0
    for s, r, t, c in statements:
        if c in "CI":
            settled += 1
            d = depth.get(enc.x(s, r, t) * (1 if c == "C" else -1))
            sheet += d is None or d >= 4
    return pool, sheet, settled


def summary(label, rows):
    pools = [p for p, _, _ in rows]
    return (f"| {label} | {len(rows)} | {min(pools)} | {statistics.median(pools):.0f} | "
            f"{sum(p >= 4 for p in pools)} of {len(rows)} | "
            f"{statistics.mean(s for _, s, _ in rows):.1f} of {statistics.mean(n for _, _, n in rows):.1f} |")


L = ["# Hard sheet statements available in Stages 2 and 3\n",
     "CPU only: `python scripts/sheet_difficulty.py`. A settled statement is *hard* if unit "
     "propagation cannot derive it, or derives it only after 4 or more rounds (`stitch/labels.py`). "
     "Gate 2 decision 4 (adopted 2026-12-18) gives each Stage 3 sheet up to 4 hard settled statements "
     "where the case has them (`stitch/sheets.py`, `scripts/harden_stage3_sheets.py`); the Stage 3 row "
     "describes the hardened sheets. Stage 2's sheets are unchanged.\n",
     "| items | n | fewest hard settled atoms | median | items with at least 4 | hard among the current sheet's settled statements (mean) |",
     "|---|---|---|---|---|---|"]
s3 = []
for p in sorted((ROOT / "data" / "stage3" / "test").glob("*.json")):
    cj = json.loads(p.read_text())
    case = World.from_json(cj["world"]).case
    honest = [Fragment.from_json(r) for r in cj["reports"] if r["witness"] not in cj["liars"]]
    s3.append(hard_counts(case, compile_all(case, honest), cj["status"], cj["statements"]))
L.append(summary("Stage 3, test cases", s3))
for size in (100, 300):
    s2 = []
    for p in sorted((ROOT / "data" / "stage2" / "test").glob("*.json")):
        cj = json.loads(p.read_text())
        case = World.from_json(cj["world"]).case
        sz = next(s for s in cj["sizes"] if s["N"] == size)
        pt = next(q for q in sz["points"] if q["offset"] == 0)
        frs = [Fragment.from_json(f) for f in sz["fragments"][:pt["k"]]]
        s2.append(hard_counts(case, compile_all(case, frs), pt["status"], pt["statements"]))
    L.append(summary(f"Stage 2, {size} reports, point N", s2))
L.append("")
text = "\n".join(L)
(ROOT / "reports" / "sheet_difficulty.md").write_text(text, encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
print(text)
