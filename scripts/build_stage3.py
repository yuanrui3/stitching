"""Build Stage 3 (lying witnesses) case files.

    python scripts/build_stage3.py --split dev --n 10
writes data/stage3/<split>/<case_id>.json for worlds 0..n-1, widths 1-3, 0-2 liars.
"""
import argparse
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.liars import LIAR_COUNTS, build_case3, case_id3, SPLIT_SEED_BASE3  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--split", choices=["dev", "test"], required=True)
ap.add_argument("--n", type=int, required=True)
ap.add_argument("--start", type=int, default=0)
args = ap.parse_args()

out = pathlib.Path("data/stage3") / args.split
out.mkdir(parents=True, exist_ok=True)
t0, attempts = time.time(), []
for i in range(args.start, args.start + args.n):
    for w in (1, 2, 3):
        for n in LIAR_COUNTS:
            p = out / f"{case_id3(args.split, SPLIT_SEED_BASE3[args.split] + i, w, n)}.json"
            if p.exists():
                continue
            c = build_case3(args.split, i, w, n)
            attempts.append(c["attempts"])
            p.write_text(json.dumps(c, separators=(",", ":")))
print(f"built {len(attempts)} cases in {time.time() - t0:.0f}s -> {out}; "
      f"attempts per case: mean {sum(attempts) / max(len(attempts), 1):.2f}, max {max(attempts, default=0)}")
