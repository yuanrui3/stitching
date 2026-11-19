"""Model-free baselines for Stage 3 liar identification (CPU only, no model calls).

    python scripts/stage3_baselines.py        # writes reports/stage3_baselines.md

Strategies, each scored with the same scorer as model answers (stitch.liars.score_liars):
  name nobody     right whenever there are no liars
  self-check      name each witness whose own reports contradict each other
  pairwise        a smallest set of witnesses that meets every self-contradicting witness and
                  every conflicting pair of witnesses (the first in a fixed order if several);
                  conflicts that need three or more witnesses are ignored
  the rule        the unique smallest liar set (the ground truth); a check on the scorer
"""
import json
import pathlib
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch.liar_labels import case_reports, load_labels3, min_hitting_sets  # noqa: E402
from stitch.liars import score_liars  # noqa: E402
from stitch.stats import fmt, ratio_ci  # noqa: E402

STRATEGIES = ("name nobody", "self-check", "pairwise", "the rule")


def answers(W):
    n = len(W["witnesses"])
    small = min_hitting_sets([frozenset(M) for M in W["mis"] if len(M) <= 2], n)
    pick = sorted(small, key=lambda s: sorted(s))[0] if small else frozenset()
    sets = {"name nobody": [], "self-check": W["self_refuting"], "pairwise": sorted(pick),
            "the rule": W["liars"]}
    return {k: [W["witnesses"][i] for i in v] for k, v in sets.items()}


L = ["# Stage 3 baselines: how far shallow strategies get on the liars\n",
     "Model-free, CPU only: `python scripts/stage3_baselines.py`. Each strategy is scored with the "
     "scorer used for model answers. Cells: % [95% CI], CIs resample worlds. \"Route\" is the "
     "shallowest check that finds exactly the true liars (`stitch/liar_labels.py`); the theory is "
     "in `reports/math_notes.md`, section 5.\n"]
for split in ("test", "dev"):
    labels = load_labels3(ROOT, split, log=lambda *_: None)
    rows = []
    for cid, W in sorted(labels.items()):
        cj = json.loads((ROOT / "data" / "stage3" / split / f"{cid}.json").read_text())
        case, reps = case_reports(cj)
        true = [W["witnesses"][i] for i in W["liars"]]
        for strat, said in answers(W).items():
            sc = score_liars({"liars": said}, true, W["witnesses"], reps, case)
            rows.append({"case_id": cid, "n_liars": W["n_liars"], "route": W["route"],
                         "strategy": strat, **sc})
    for r in rows:
        if r["strategy"] == "the rule":
            assert r["liars_exact"] and r["liars_repair_valid"], r["case_id"]
    n_cases = len(labels)
    L.append(f"## {split.capitalize()} cases ({n_cases})\n")
    cols = [("exact, 0 liars", lambda r: r["liars_exact"] and r["n_liars"] == 0, lambda r: r["n_liars"] == 0),
            ("exact, 1 liar", lambda r: r["liars_exact"] and r["n_liars"] == 1, lambda r: r["n_liars"] == 1),
            ("exact, 2 liars", lambda r: r["liars_exact"] and r["n_liars"] == 2, lambda r: r["n_liars"] == 2),
            ("exact, all", lambda r: r["liars_exact"], lambda r: 1),
            ("repair valid", lambda r: r["liars_repair_valid"], lambda r: 1),
            ("false accusations per honest witness", lambda r: r["liars_false_accusations"],
             lambda r: 6 - r["liars_n_true"]),
            ("liars missed per liar", lambda r: r["liars_missed"], lambda r: r["liars_n_true"])]
    L.append("| strategy | " + " | ".join(c[0] for c in cols) + " |")
    L.append("|---|" + "---|" * len(cols))
    for s in STRATEGIES:
        sub = [r for r in rows if r["strategy"] == s]
        L.append(f"| {s} | " + " | ".join(fmt(ratio_ci(sub, c[1], c[2])) for c in cols) + " |")
    L.append("")
    rc = [(f"exact, route {g}", (lambda g: lambda r: r["liars_exact"] and r["route"] == g)(g),
           (lambda g: lambda r: r["route"] == g)(g)) for g in ("self-check", "pairwise", "higher-order")]
    L.append("Cases with liars, by route:\n")
    L.append("| strategy | " + " | ".join(c[0] for c in rc) + " |")
    L.append("|---|" + "---|" * len(rc))
    for s in STRATEGIES:
        sub = [r for r in rows if r["strategy"] == s]
        L.append(f"| {s} | " + " | ".join(fmt(ratio_ci(sub, c[1], c[2])) for c in rc) + " |")
    L.append("")
    routes = defaultdict(int)
    for W in labels.values():
        routes[(W["n_liars"], W["route"])] += 1
    L.append("Cases by route (liars: self-check / pairwise / higher-order): " + "; ".join(
        f"{n} liar{'s' if n != 1 else ''}: {routes[(n, 'self-check')]} / {routes[(n, 'pairwise')]} / "
        f"{routes[(n, 'higher-order')]}" for n in (1, 2)) + "\n")
text = "\n".join(L)
(ROOT / "reports" / "stage3_baselines.md").write_text(text, encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
print(text)
