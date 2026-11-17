"""Build Stage 2 (street) case files.

    python scripts/build_stage2.py --split dev --n 10
writes data/stage2/<split>/<case_id>.json for worlds 0..n-1 at widths 1, 2, 3.
"""
import argparse
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.street import build_case2  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--split", choices=["dev", "test"], required=True)
ap.add_argument("--n", type=int, required=True)
ap.add_argument("--start", type=int, default=0)
ap.add_argument("--widths", default="1,2,3")
args = ap.parse_args()

out = pathlib.Path("data/stage2") / args.split
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
for i in range(args.start, args.start + args.n):
    for w in (int(x) for x in args.widths.split(",")):
        p = out / f"s2-{args.split}-{i + (100_000 if args.split == 'test' else 0):06d}-w{w}.json"
        if p.exists():
            continue
        c = build_case2(args.split, i, w)
        p.write_text(json.dumps(c, separators=(",", ":")))
        print(f"{c['id']}: pool {c['n_pool']}, needle {c['needle_size']}, distinct reports "
              f"{[s['n_distinct_reports'] for s in c['sizes']]} ({time.time() - t0:.0f}s)", flush=True)
print(f"done in {time.time() - t0:.0f}s -> {out}")
