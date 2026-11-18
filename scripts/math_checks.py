"""CPU-only checks of the mathematical analysis in reports/math_notes.md. No API calls.

    python scripts/math_checks.py            # all parts, writes reports/math_checks.json
    python scripts/math_checks.py --part snap,levels

Parts:
  snap      Stage 1: does a coupon-collector model over single decisive facts predict
            the snap point? How often is the snap reached by combining facts instead?
  levels    Stage 1: propagation level of each settled fact (0 = unit propagation,
            1 = one failed-literal probe, 2 = deeper), and model accuracy by level.
  posterior Stage 1 pre-snap items: share of accounts per culprit, and whether a model
            that over-claims names the most likely suspect.
  liars     Stage 3: the refutation redundancy of each liar (the uniqueness theorem).
  street    Stage 2: size of the minimal settling set, distinct facts, repeats by size.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import pathlib
import random
import statistics
import sys
from collections import Counter, defaultdict

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch.build import load_case  # noqa: E402
from stitch.count import all_paths, count_accounts  # noqa: E402
from stitch.fragments import Fragment, clause_key, clause_pool, compile_all, compile_fragment  # noqa: E402
from stitch.sat import SOLVER, Encoder  # noqa: E402

DATA = ROOT / "data"


def stage1_cases(splits=("dev", "test")):
    for split in splits:
        for p in sorted((DATA / "stage1" / split).glob("*.json")):
            yield json.loads(p.read_text())


def solver_for(case, cons):
    enc = Encoder(case)
    s = Solver(name=SOLVER, bootstrap_with=enc.background())
    for con in cons:
        for cl in enc.encode(con):
            s.add_clause(cl)
    return enc, s


# ---- snap: coupon collector over decisive single facts -----------------------------------

def part_snap(out):
    rows = []
    for cj in stage1_cases():
        world, frags = load_case(cj)
        case = world.case
        ri, ti = case.incident
        culprit = cj["culprit"]
        n_pool, snap = cj["n_pool"], cj["snap"]
        seq = frags[:n_pool]                      # each distinct clause once, random order
        others = [s for s in range(case.S) if s != culprit]
        enc, s = solver_for(case, [])
        acts = []
        for f in seq:                             # one activation literal per fact
            enc.top += 1
            a = enc.top
            for con in compile_fragment(case, f):
                for cl in enc.encode(con):
                    s.add_clause([-a] + cl)
            acts.append(a)
        # decisive[j] = positions of facts that alone (with the world rules) rule j out
        decisive = {j: [i for i, a in enumerate(acts)
                        if not s.solve(assumptions=[a, enc.x(j, ri, ti)])] for j in others}
        s.delete()
        first = {j: (min(p) + 1 if p else None) for j, p in decisive.items()}
        single_snap = None if any(v is None for v in first.values()) else max(first.values())
        # Monte Carlo over random orders: E[snap if only single decisive facts counted]
        m = {j: len(p) for j, p in decisive.items()}
        rng = random.Random(f"snapmc-{cj['id']}")
        mc = []
        if single_snap is not None:
            idx = list(range(n_pool))
            for _ in range(400):
                rng.shuffle(idx)
                pos = {i: k for k, i in enumerate(idx)}
                mc.append(max(min(pos[i] for i in decisive[j]) + 1 for j in others))
        # closed form if the decisive sets were disjoint and of equal size m: E[max of first arrivals]
        rows.append({"id": cj["id"], "width": cj["width"], "n_pool": n_pool, "snap": snap,
                     "m": m, "single_snap": single_snap,
                     "mc_mean": statistics.mean(mc) if mc else None,
                     "combo": single_snap is None or single_snap > snap})
    by_w = {}
    for w in (1, 2, 3):
        R = [r for r in rows if r["width"] == w]
        ok = [r for r in R if r["single_snap"] is not None]
        by_w[w] = {
            "cases": len(R),
            "pool_mean": statistics.mean(r["n_pool"] for r in R),
            "snap_mean": statistics.mean(r["snap"] for r in R),
            "snap_over_pool": statistics.mean(r["snap"] / r["n_pool"] for r in R),
            "decisive_per_person_mean": statistics.mean(v for r in R for v in r["m"].values()),
            "people_with_no_decisive_fact": sum(1 for r in R for v in r["m"].values() if v == 0),
            "share_snap_needs_combination": sum(r["combo"] for r in R) / len(R),
            "single_model_pred_snap_mean": statistics.mean(r["mc_mean"] for r in ok) if ok else None,
            "actual_snap_mean_same_cases": statistics.mean(r["snap"] for r in ok) if ok else None,
        }
    out["snap"] = {"by_width": by_w}
    print("snap:", json.dumps(by_w, indent=1))


# ---- levels: how much reasoning a settled fact needs --------------------------------------

def _implied(s, assumptions):
    ok, lits = s.propagate(assumptions=assumptions)
    return ok, set(lits)


def level_table(case, cons, targets):
    """Level of each target literal (int, already signed so that it is entailed).

    0: unit propagation from the facts derives it.
    1: derived after failed-literal probing to a fixpoint (assume v, propagate, conflict => not v).
    2: entailed, but neither of the above derives it (needs case splits).
    """
    # The solver's propagate() reports only what follows from the assumptions, not facts it
    # holds at level 0, so the one-literal clauses (alibis, absences, width-1 sightings) are
    # kept out of the solver and passed as assumptions instead.
    enc = Encoder(case)
    clauses = enc.background() + [cl for con in cons for cl in enc.encode(con)]
    base = sorted({cl[0] for cl in clauses if len(cl) == 1})
    s = Solver(name=SOLVER, bootstrap_with=[cl for cl in clauses if len(cl) > 1])
    ok, units = _implied(s, base)
    assert ok, "facts are consistent, so unit propagation cannot fail"
    lv = {t: 0 for t in targets if t in units}
    nx = enc.nx
    known = set(units)
    changed = True
    while changed:                                 # failed-literal probing to a fixpoint
        changed = False
        for v in range(1, nx + 1):
            for lit in (v, -v):
                if lit in known or -lit in known:
                    continue
                ok, _ = _implied(s, sorted(known) + [lit])
                if not ok:
                    ok2, imp = _implied(s, sorted(known) + [-lit])
                    known |= imp | {-lit}
                    changed = True
    for t in targets:
        if t not in lv:
            lv[t] = 1 if t in known else 2
    s.delete()
    return lv


def _rows(run):
    p = ROOT / "runs" / run / "scores.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def part_levels(out):
    runs = {"haiku": _rows("s1-haiku"), "gemini": _rows("s1-gemini-flash-lite"),
            "haiku_dev": _rows("pilot-haiku"), "gemini_dev": _rows("pilot-gemini-flash-lite")}
    score_by_item = {name: {r["item_id"]: r for r in rows} for name, rows in runs.items()}
    stmt_rows, verdict_rows = [], []
    for cj in stage1_cases():
        world, frags = load_case(cj)
        case = world.case
        enc = Encoder(case)
        ri, ti = case.incident
        for p in cj["points"]:
            k = p["k"]
            cons = compile_all(case, frags[:k])
            stmts = p["statements"]
            targets = {}
            for i, (s_, r, t, c) in enumerate(stmts):
                if c in "CI":
                    v = enc.x(s_, r, t)
                    targets[i] = v if c == "C" else -v
            culprit_lit = None
            if len(p["culprits"]) == 1:
                culprit_lit = enc.x(p["culprits"][0], ri, ti)
            tl = list(targets.values()) + ([culprit_lit] if culprit_lit else [])
            lv = level_table(case, cons, tl) if tl else {}
            for style in ("plain", "formal"):
                iid = f"{cj['id']}-k{k:03d}-{style}"
                for name, sc in score_by_item.items():
                    r = sc.get(iid)
                    if not r:
                        continue
                    pairs = r["sheet_pairs"]
                    for i, lit in targets.items():
                        truth, ans = pairs[2 * i], pairs[2 * i + 1]
                        stmt_rows.append({"run": name, "width": cj["width"], "level": lv[lit],
                                          "correct": truth == ans, "said_open": ans == "O"})
                    if culprit_lit:
                        verdict_rows.append({"run": name, "width": cj["width"],
                                             "level": lv[culprit_lit],
                                             "correct": r["verdict_correct"]})
            # level distribution of settled statements and the culprit, model-free
            for i, lit in targets.items():
                stmt_rows.append({"run": "_all", "width": cj["width"], "level": lv[lit],
                                  "correct": None, "said_open": None})
            if culprit_lit:
                verdict_rows.append({"run": "_all", "width": cj["width"],
                                     "level": lv[culprit_lit], "correct": None})

    def tab(rows, key):
        t = {}
        for name in sorted({r["run"] for r in rows}):
            for w in (1, 2, 3):
                for L in (0, 1, 2):
                    sub = [r for r in rows if r["run"] == name and r["width"] == w and r["level"] == L]
                    if not sub:
                        continue
                    cell = {"n": len(sub)}
                    if name != "_all":
                        cell["correct"] = sum(r["correct"] for r in sub) / len(sub)
                        if key == "stmt":
                            cell["said_open"] = sum(r["said_open"] for r in sub) / len(sub)
                    t[f"{name}|w{w}|L{L}"] = cell
        return t
    out["levels"] = {"statements": tab(stmt_rows, "stmt"), "verdict": tab(verdict_rows, "verdict")}
    print("levels: statements", json.dumps(out["levels"]["statements"], indent=0))
    print("levels: verdict", json.dumps(out["levels"]["verdict"], indent=0))


# ---- posterior: probability vs possibility ------------------------------------------------

def part_posterior(out):
    runs = {"haiku": _rows("s1-haiku"), "gemini": _rows("s1-gemini-flash-lite"),
            "haiku_dev": _rows("pilot-haiku"), "gemini_dev": _rows("pilot-gemini-flash-lite")}
    by_item = {name: {r["item_id"]: r for r in rows} for name, rows in runs.items()}
    res = []
    for cj in stage1_cases():
        world, frags = load_case(cj)
        case = world.case
        ri, ti = case.incident
        names = case.names
        paths = all_paths(case)
        for p in cj["points"]:
            if p["offset"] >= 0:
                continue
            cons = compile_all(case, frags[:p["k"]])
            n = {s: count_accounts(case, cons + [((s, ((ri, ti, True),)),)], paths)
                 for s in p["culprits"]}
            tot = sum(n.values())
            post = {s: c / tot for s, c in n.items()}
            mode = max(post, key=post.get)
            for style in ("plain", "formal"):
                iid = f"{cj['id']}-k{p['k']:03d}-{style}"
                for name, sc in by_item.items():
                    r = sc.get(iid)
                    if not r:
                        continue
                    said = r["verdict"]
                    named = names.index(said) if said in names else None
                    res.append({"run": name, "width": cj["width"], "pmax": post[mode],
                                "p_true": post.get(cj["culprit"], 0.0),
                                "over": bool(r["verdict_over"]),
                                "named_mode": named == mode if named is not None else None,
                                "named_true": named == cj["culprit"] if named is not None else None,
                                "p_named": post.get(named, 0.0) if named is not None else None,
                                "n_possible": len(p["culprits"])})
    summ = {}
    for name in sorted({r["run"] for r in res}):
        R = [r for r in res if r["run"] == name]
        O = [r for r in R if r["over"] and r["named_mode"] is not None]
        bins = [(0, .5), (.5, .8), (.8, .95), (.95, 1.01)]
        summ[name] = {
            "pre_snap_items": len(R),
            "over_claims": len(O),
            "over_named_mode": sum(r["named_mode"] for r in O) / len(O) if O else None,
            "over_named_true_culprit": sum(r["named_true"] for r in O) / len(O) if O else None,
            "chance_named_mode_if_uniform": (statistics.mean(1 / r["n_possible"] for r in O)
                                             if O else None),
            "mean_p_of_named": statistics.mean(r["p_named"] for r in O) if O else None,
            "over_named_ruled_out": sum(r["p_named"] == 0 for r in O) / len(O) if O else None,
            "over_rate_by_pmax": {f"{lo}-{min(hi, 1)}": (
                sum(r["over"] for r in R if lo <= r["pmax"] < hi) /
                max(1, sum(1 for r in R if lo <= r["pmax"] < hi)),
                sum(1 for r in R if lo <= r["pmax"] < hi)) for lo, hi in bins},
        }
    allp = [r["pmax"] for r in res if r["run"] in ("haiku", "haiku_dev")]
    out["posterior"] = {"by_run": summ,
                        "pmax_quartiles_pre_snap": statistics.quantiles(allp, n=4) if allp else None}
    print("posterior:", json.dumps(out["posterior"], indent=1))


# ---- liars: refutation redundancy ----------------------------------------------------------

def part_liars(out):
    from stitch.world import World
    rows = []
    for split in ("dev", "test"):
        for pth in sorted((DATA / "stage3" / split).glob("*.json")):
            cj = json.loads(pth.read_text())
            world = World.from_json(cj["world"])
            case = world.case
            W = len(cj["witnesses"])
            rep = defaultdict(list)
            for r in cj["reports"]:
                rep[r["witness"]].extend(compile_fragment(case, Fragment.from_json(r)))
            enc = Encoder(case)
            s = Solver(name=SOLVER, bootstrap_with=enc.background())
            sel = {}
            for w in range(W):
                enc.top += 1
                sel[w] = enc.top
                for con in rep[w]:
                    for cl in enc.encode(con):
                        s.add_clause([-sel[w]] + cl)

            def consistent(keep):
                return s.solve(assumptions=[sel[w] for w in keep])
            liars = cj["liars"]
            honest = [w for w in range(W) if w not in liars]
            red = {}
            for a in liars:   # fewest honest witnesses to drop so that a's reports fit the rest
                red[a] = next((k for k in range(len(honest) + 1)
                               if any(consistent([a] + [h for h in honest if h not in H])
                                      for H in itertools.combinations(honest, k))), None)
            # the theorem's condition, checked directly: every swap of k liars for k honest fails
            cond = all(not consistent([w for w in range(W) if w not in (set(liars) - set(A)) | set(H)])
                       for k in range(1, len(liars) + 1)
                       for A in itertools.combinations(liars, k)
                       for H in itertools.combinations(honest, k))
            s.delete()
            rows.append({"n_liars": cj["n_liars"], "width": cj["width"], "attempts": cj["attempts"],
                         "redundancy": list(red.values()), "theorem_condition": cond,
                         "n_reports": len(cj["reports"])})
    summ = {}
    for n in (0, 1, 2):
        R = [r for r in rows if r["n_liars"] == n]
        if not R:
            continue
        reds = [x for r in R for x in r["redundancy"]]
        summ[f"L{n}"] = {
            "cases": len(R),
            "attempts_mean": statistics.mean(r["attempts"] for r in R),
            "acceptance_rate": len(R) / sum(r["attempts"] for r in R),
            "theorem_condition_holds": sum(r["theorem_condition"] for r in R),
            "redundancy_counts": dict(sorted(Counter("self" if x is None else str(x) for x in reds).items())),
            "min_redundancy_ge_f_plus_1": sum(1 for r in R if r["redundancy"]
                                              and min(99 if x is None else x for x in r["redundancy"]) >= n + 1),
        }
    out["liars"] = summ
    print("liars:", json.dumps(summ, indent=1))


# ---- street: what grows with size ----------------------------------------------------------

def part_street(out):
    rows = []
    for split in ("dev", "test"):
        for pth in sorted((DATA / "stage2" / split).glob("*.json")):
            cj = json.loads(pth.read_text())
            rows.append(cj)
    if not rows:
        out["street"] = None
        return
    keys = sorted(rows[0].keys())
    summ = {"case_keys": keys}
    from stitch.world import World
    per = defaultdict(list)
    for cj in rows:
        world = World.from_json(cj["world"])
        case = world.case
        w = cj["width"]
        pool = clause_pool(world, w)
        for h in cj["sizes"]:
            frs = [Fragment.from_json(f) for f in h["fragments"]]
            distinct = len({clause_key(case, f) for f in frs})
            per[(w, h["N"])].append({"pool": len(pool), "distinct": distinct, "N": len(frs),
                                     "needle": cj["needle_size"]})
    summ["by_width_size"] = {f"w{w}|N{N}": {
        "pool_mean": statistics.mean(x["pool"] for x in v),
        "distinct_mean": statistics.mean(x["distinct"] for x in v),
        "repeat_share": statistics.mean(1 - x["distinct"] / x["N"] for x in v),
        "needle_mean": (statistics.mean(x["needle"] for x in v)
                        if all(x["needle"] is not None for x in v) else None)}
        for (w, N), v in sorted(per.items())}
    out["street"] = summ
    print("street:", json.dumps(summ, indent=1))


# ---- depth: rounds of unit propagation a settled fact needs ---------------------------------

def up_depth(case, cons):
    """Round in which unit propagation first derives each literal (0 = stated as a unit fact).

    Round d+1 adds every literal forced by a clause whose other literals are all false by
    round d. Literals never derived are absent. Multi-literal disjuncts go through one
    auxiliary variable, which adds a round; the same holds for every item, so depths compare.
    """
    enc = Encoder(case)
    clauses = enc.background() + [cl for con in cons for cl in enc.encode(con)]
    depth = {cl[0]: 0 for cl in clauses if len(cl) == 1}
    d = 0
    while True:
        new = {}
        for cl in clauses:
            if any(l in depth for l in cl):
                continue
            open_ = [l for l in cl if -l not in depth]
            if len(open_) == 1 and open_[0] not in new:
                new[open_[0]] = d + 1
        if not new:
            return depth
        depth.update(new)
        d += 1


def part_depth(out):
    runs = {"haiku": _rows("s1-haiku"), "gemini": _rows("s1-gemini-flash-lite"),
            "haiku_dev": _rows("pilot-haiku"), "gemini_dev": _rows("pilot-gemini-flash-lite")}
    by_item = {name: {r["item_id"]: r for r in rows} for name, rows in runs.items()}
    rows = []
    for cj in stage1_cases():
        world, frags = load_case(cj)
        case = world.case
        enc = Encoder(case)
        ri, ti = case.incident
        for p in cj["points"]:
            dep = up_depth(case, compile_all(case, frags[:p["k"]]))
            items = []
            for i, (s_, r, t, c) in enumerate(p["statements"]):
                if c in "CI":
                    lit = enc.x(s_, r, t) * (1 if c == "C" else -1)
                    items.append(("stmt", i, dep.get(lit)))
            if len(p["culprits"]) == 1:
                negs = [dep.get(-enc.x(j, ri, ti)) for j in range(case.S) if j != p["culprits"][0]]
                items.append(("verdict", None, None if None in negs else max(negs)))
            for style in ("plain", "formal"):
                iid = f"{cj['id']}-k{p['k']:03d}-{style}"
                for name, sc in by_item.items():
                    r = sc.get(iid)
                    if not r:
                        continue
                    for kind, i, dd in items:
                        ok = (r["sheet_pairs"][2 * i] == r["sheet_pairs"][2 * i + 1]
                              if kind == "stmt" else r["verdict_correct"])
                        rows.append({"run": name, "kind": kind, "width": cj["width"],
                                     "depth": dd, "correct": ok})
    def band(d):
        return "none" if d is None else ("0-1" if d <= 1 else "2-3" if d <= 3 else "4-6" if d <= 6 else "7+")
    res = {}
    for name in sorted(runs):
        for kind in ("stmt", "verdict"):
            for w in (1, 2, 3):
                for b in ("0-1", "2-3", "4-6", "7+", "none"):
                    sub = [r for r in rows if r["run"] == name and r["kind"] == kind
                           and r["width"] == w and band(r["depth"]) == b]
                    if sub:
                        res[f"{name}|{kind}|w{w}|d{b}"] = {
                            "n": len(sub), "correct": round(sum(r["correct"] for r in sub) / len(sub), 3)}
    out["depth"] = res
    print("depth:", json.dumps(res, indent=0))


# ---- icc: how much items from one world move together --------------------------------------

def _icc(groups):
    """One-way ANOVA intraclass correlation for unbalanced groups of 0/1 outcomes."""
    k = len(groups)
    N = sum(len(g) for g in groups)
    grand = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in groups)
    ssw = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups)
    msb, msw = ssb / (k - 1), ssw / (N - k)
    m0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    return (msb - msw) / (msb + (m0 - 1) * msw) if (msb + (m0 - 1) * msw) else 0.0, N / k


def part_icc(out):
    from stitch.stats import world_of
    res = {}
    for run in ("s1-haiku", "s1-gemini-flash-lite", "pilot-haiku", "pilot-gemini-flash-lite"):
        rows = _rows(run)
        if not rows:
            continue
        for metric, f in (("verdict", lambda r: int(r["verdict_correct"])),
                          ("sheet_all12", lambda r: int(r["sheet_correct"] == r["sheet_n"])),
                          ("account", lambda r: int(bool(r.get("account_valid"))))):
            by = defaultdict(list)
            for r in rows:
                by[world_of(r)].append(f(r))
            icc, m = _icc(list(by.values()))
            de = 1 + (m - 1) * max(icc, 0)
            res[f"{run}|{metric}"] = {"worlds": len(by), "items_per_world": round(m, 1),
                                      "icc": round(icc, 3), "design_effect": round(de, 2),
                                      "effective_n": round(len(rows) / de, 1)}
    out["icc"] = res
    print("icc:", json.dumps(res, indent=1))


PARTS = {"snap": part_snap, "levels": part_levels, "posterior": part_posterior,
         "liars": part_liars, "street": part_street, "icc": part_icc, "depth": part_depth}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default=",".join(PARTS))
    a = ap.parse_args()
    path = ROOT / "reports" / "math_checks.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    for name in a.part.split(","):
        PARTS[name](out)
        path.write_text(json.dumps(out, indent=1))
    print(f"wrote {path}")
