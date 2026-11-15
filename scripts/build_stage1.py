"""Build Stage 1 case files.

    python scripts/build_stage1.py --split dev --n 30
writes data/stage1/<split>/<case_id>.json for worlds 0..n-1 at widths 1, 2, 3.
"""
import argparse
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.build import WIDTHS, build_case  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--split", choices=["dev", "test"], required=True)
ap.add_argument("--n", type=int, required=True)
ap.add_argument("--start", type=int, default=0)
args = ap.parse_args()

out = pathlib.Path("data/stage1") / args.split
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
for i in range(args.start, args.start + args.n):
    for w in WIDTHS:
        c = build_case(args.split, i, w)
        (out / f"{c['id']}.json").write_text(json.dumps(c, separators=(",", ":")))
print(f"built {args.n * len(WIDTHS)} cases in {time.time() - t0:.1f}s -> {out}")
