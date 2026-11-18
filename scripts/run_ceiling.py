"""Translator ceiling over every item of a split. Must score 100% on every measure.

    python scripts/run_ceiling.py --split dev [--stage 2]
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.ceiling import ceiling_answer  # noqa: E402
from stitch.items import iter_items  # noqa: E402
from stitch.score import score_answer  # noqa: E402
from stitch.street import iter_items2  # noqa: E402
from stitch.liars import ceiling_answer3, iter_items3, score_liars  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--split", choices=["dev", "test"], required=True)
ap.add_argument("--stage", type=int, choices=[1, 2, 3], default=1)
args = ap.parse_args()

n = bad = 0
items_of = {1: iter_items, 2: iter_items2, 3: iter_items3}[args.stage]
for path in sorted((pathlib.Path(f"data/stage{args.stage}") / args.split).glob("*.json")):
    cj = json.loads(path.read_text())
    for it in items_of(cj):
        ans = (ceiling_answer3 if args.stage == 3 else ceiling_answer)(it["prompt"])
        sc = score_answer(it["_case"], it["k"], it["snap"], it["_culprit"], it["_statements"],
                          it["_cons"], ans)
        ok = (sc["verdict_correct"] and sc["sheet_correct"] == sc["sheet_n"]
              and sc["account_valid"])
        if args.stage == 3:
            ok = ok and score_liars(ans, it["_liars"])["liars_exact"]
        n += 1
        if not ok:
            bad += 1
            print("FAIL", it["item_id"], {k: v for k, v in sc.items() if k != "sheet_pairs"},
                  sc["sheet_pairs"])
print(f"translator ceiling: {n - bad}/{n} items fully correct ({100 * (n - bad) / max(n, 1):.1f}%)")
sys.exit(1 if bad else 0)
