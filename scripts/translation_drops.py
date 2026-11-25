"""Which reports do models lose when translating them into the solve tool? (CPU only)

    python scripts/translation_drops.py      # writes reports/translation_drops.md

For each with-solver item, the model's fullest tool call (most constraints; latest on ties,
the same call the run's scorer compares) is checked report by report, by meaning rather
than wording:
  kept     the model's constraints plus the world rules imply the report
  dropped  they do not
  wrong    a constraint of the model's that the true reports (plus the rules) do not imply
The translation "preserves the answers" when, solved on its own, it gives the same set of
possible culprits and the same certain/impossible/open status for all 12 sheet statements as
the true reports do.
"""
import json
import pathlib
import sys
from collections import defaultdict

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch.build import load_case  # noqa: E402
from stitch.fragments import compile_fragment  # noqa: E402
from stitch.sat import SOLVER, Encoder, TruthEngine  # noqa: E402
from stitch.solver_tool import InputError, to_constraints  # noqa: E402
from stitch.stats import fmt, ratio_ci  # noqa: E402

RUNS = [("s1-solver-haiku", "Haiku 5.5"), ("s1-solver-opus", "Opus 5.5"),
        ("s1-solver-gemini", "Gemini 3.5 Flash-Lite")]
KINDS = ("alibi", "sighting", "movement", "absence")


def implies(case, premises, con) -> bool:
    """Do the world rules plus `premises` (constraints) imply constraint `con`?"""
    enc = Encoder(case)
    s = Solver(name=SOLVER, bootstrap_with=enc.background())
    for p in premises:
        for cl in enc.encode(p):
            s.add_clause(cl)
    for who, lits in con:                    # not (OR of ANDs) = AND of (OR of negated literals)
        s.add_clause([-enc.lit(who, lit) for lit in lits])
    ok = s.solve()
    s.delete()
    return not ok


def status_of(case, cons, statements):
    eng = TruthEngine(case)
    eng.add_constraints(cons)
    pt = eng.truth()
    eng.close()
    if not pt.consistent:
        return None, None
    enc = Encoder(case)
    return tuple(pt.culprits), tuple(pt.status[enc.x(s, r, t) - 1] for s, r, t, _ in statements)


def fullest(calls):
    good = [c for c in calls or [] if not c.get("is_error")]
    if not good:
        return None
    return max(enumerate(good), key=lambda e: (len(e[1]["input"].get("constraints") or []), e[0]))[1]


cases = {}
L = ["# Which reports get lost in translation\n",
     "CPU only: `python scripts/translation_drops.py`. With-solver runs on Stage 1 test items "
     "(10 worlds × 3 widths × offsets −3, −1, 0, +1 × 2 renderings). Each report is checked by "
     "meaning: it is *kept* if the model's fullest translation, with the world rules, implies it. "
     "A model constraint is *wrong* if the true reports do not imply it. A translation *preserves "
     "the answers* if, solved alone, it gives the same possible culprits and the same status for all "
     "12 sheet statements as the true reports. Cells: % [95% CI], CIs resample worlds.\n"]
any_run = False
for run, name in RUNS:
    path = ROOT / "runs" / run / "answers.jsonl"
    if not path.exists():
        continue
    any_run = True
    scores = {json.loads(x)["item_id"]: json.loads(x)
              for x in (ROOT / "runs" / run / "scores.jsonl").read_text().splitlines() if x.strip()}
    items, reps = [], []
    for x in path.read_text(encoding="utf-8").splitlines():
        if not x.strip():
            continue
        a = json.loads(x)
        cid = a["case_id"]
        if cid not in cases:
            cj = json.loads((ROOT / "data" / "stage1" / "test" / f"{cid}.json").read_text())
            world, frags = load_case(cj)
            cases[cid] = (world.case, frags, {p["k"]: p for p in cj["points"]})
        case, frags, points = cases[cid]
        k = a["k"]
        call = fullest(a.get("tool_calls"))
        try:
            mine = to_constraints(case, call["input"]) if call else []
        except InputError:
            mine = []
        truth = [c for f in frags[:k] for c in compile_fragment(case, f)]
        n = len(frags[:k])
        for i, f in enumerate(frags[:k]):
            cons = compile_fragment(case, f)
            kept = all(implies(case, mine, c) for c in cons)
            reps.append({"case_id": cid, "style": a["style"], "kind": f.kind, "kept": kept,
                         "third": min(2, 3 * i // n)})
        wrong = sum(not implies(case, truth, c) for c in mine)
        st = points[k]["statements"]
        same = call is not None and status_of(case, mine, st) == status_of(case, truth, st)
        sc = scores[a["item_id"]]
        items.append({"case_id": cid, "style": a["style"], "width": a["width"],
                      "n_reports": n, "dropped": sum(1 for r in reps[-n:] if not r["kept"]),
                      "wrong": wrong, "preserves": same, "used": call is not None,
                      "fully_right": sc["verdict_correct"] and sc["sheet_correct"] == sc["sheet_n"]
                      and sc["account_valid"]})
    L.append(f"## {name}\n")
    L.append("| rendering | items | reports kept | items with no report dropped | wrong constraints per item | translation preserves the answers | fully right |")
    L.append("|---|---|---|---|---|---|---|")
    for style in ("plain", "formal", None):
        I = [x for x in items if style is None or x["style"] == style]
        R = [x for x in reps if style is None or x["style"] == style]
        L.append(f"| {style or 'all'} | {len(I)} | {fmt(ratio_ci(R, lambda r: r['kept'], lambda r: 1))} | "
                 f"{fmt(ratio_ci(I, lambda i: i['dropped'] == 0, lambda i: 1))} | "
                 f"{sum(i['wrong'] for i in I) / len(I):.2f} | "
                 f"{fmt(ratio_ci(I, lambda i: i['preserves'], lambda i: 1))} | "
                 f"{fmt(ratio_ci(I, lambda i: i['fully_right'], lambda i: 1))} |")
    L.append("")
    L.append("**Reports kept, by kind and rendering**\n")
    L.append("| kind | plain | formal |")
    L.append("|---|---|---|")
    for kind in KINDS:
        cells = []
        for style in ("plain", "formal"):
            R = [r for r in reps if r["kind"] == kind and r["style"] == style]
            cells.append(f"{fmt(ratio_ci(R, lambda r: r['kept'], lambda r: 1))} (n={len(R)})" if R else "–")
        L.append(f"| {kind} | " + " | ".join(cells) + " |")
    L.append("")
    L.append("**Reports kept, by position in the report list**\n")
    L.append("| position | plain | formal |")
    L.append("|---|---|---|")
    for third, label in enumerate(("first third", "middle third", "last third")):
        cells = []
        for style in ("plain", "formal"):
            R = [r for r in reps if r["third"] == third and r["style"] == style]
            cells.append(fmt(ratio_ci(R, lambda r: r["kept"], lambda r: 1)))
        L.append(f"| {label} | " + " | ".join(cells) + " |")
    L.append("")
    L.append("**Fully right, by whether the translation preserves the answers**\n")
    L.append("| translation | items | fully right |")
    L.append("|---|---|---|")
    for flag, label in ((True, "preserves the answers"), (False, "changes some answer")):
        I = [x for x in items if x["used"] and x["preserves"] == flag]
        L.append(f"| {label} | {len(I)} | {fmt(ratio_ci(I, lambda i: i['fully_right'], lambda i: 1)) if I else '–'} |")
    I = [x for x in items if not x["used"]]
    if I:
        L.append(f"| no tool call | {len(I)} | {fmt(ratio_ci(I, lambda i: i['fully_right'], lambda i: 1))} |")
    L.append("")
if not any_run:
    L.append("No with-solver run found.\n")
text = "\n".join(L)
(ROOT / "reports" / "translation_drops.md").write_text(text, encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
print(text)
