"""Difficulty labels for Stage 1 items, computed from the case files only (no model output).

Exploratory, added 2026-11-19 after the Stage 1 predictions in PLAN.md were fixed; the
reasoning behind each label is in reports/math_notes.md.

Per case (one world at one width):
  snap_by        "single" if every non-culprit is ruled out by some single report within the
                 first k* reports (k* = snap point), else "combination"
  amplification  (first prefix at which single reports alone would settle the case) / k*
Per ladder point:
  culprit_level, culprit_depth   (post-snap points) how much reasoning naming the culprit needs
  p_max, n_possible, posterior   (pre-snap points) each possible culprit's share of accounts
Per sheet statement:
  level, depth   (certain/impossible statements)
  p_true         (open statements) share of accounts in which the statement is true

Level 0: unit propagation (UP) over the rules and reports derives the fact. Level 1: failed-
literal probing to a fixpoint derives it. Level 2: entailed, but neither does (case splits).
Depth: the UP round in which the fact first appears (0 = stated as a one-literal report);
None if UP never derives it.
"""
from __future__ import annotations

import json
import pathlib

from pysat.solvers import Solver

from .build import load_case
from .count import all_paths, count_accounts
from .fragments import compile_all, compile_fragment
from .sat import SOLVER, Encoder

LABELS_VERSION = "L1"


def up_depth(case, cons) -> dict[int, int]:
    """Round in which unit propagation first derives each literal (0 = a one-literal clause).

    Round d+1 adds every literal forced by a clause whose other literals are all false by
    round d. Multi-literal disjuncts go through one auxiliary variable, which adds a round
    for every item alike.
    """
    enc = Encoder(case)
    clauses = enc.background() + [cl for con in cons for cl in enc.encode(con)]
    depth = {cl[0]: 0 for cl in clauses if len(cl) == 1}
    d = 0
    while True:
        new = {}
        for cl in clauses:
            if any(lit in depth for lit in cl):
                continue
            open_ = [lit for lit in cl if -lit not in depth]
            if len(open_) == 1 and open_[0] not in new:
                new[open_[0]] = d + 1
        if not new:
            return depth
        depth.update(new)
        d += 1


def _implied(s, assumptions):
    ok, lits = s.propagate(assumptions=assumptions)
    return ok, set(lits)


def level_table(case, cons, targets) -> dict[int, int]:
    """Level (0, 1 or 2) of each target literal; each target must be entailed.

    pysat's propagate() reports only what follows from the assumptions, not what the solver
    holds at level 0, so one-literal clauses are passed as assumptions rather than added.
    """
    enc = Encoder(case)
    clauses = enc.background() + [cl for con in cons for cl in enc.encode(con)]
    base = sorted({cl[0] for cl in clauses if len(cl) == 1})
    s = Solver(name=SOLVER, bootstrap_with=[cl for cl in clauses if len(cl) > 1])
    ok, units = _implied(s, base)
    assert ok, "facts are consistent, so unit propagation cannot fail"
    lv = {t: 0 for t in targets if t in units}
    known = set(units)
    changed = True
    while changed:                                 # failed-literal probing to a fixpoint
        changed = False
        for v in range(1, enc.nx + 1):
            for lit in (v, -v):
                if lit in known or -lit in known:
                    continue
                ok, _ = _implied(s, sorted(known) + [lit])
                if not ok:
                    _, imp = _implied(s, sorted(known) + [-lit])
                    known |= imp | {-lit}
                    changed = True
    for t in targets:
        if t not in lv:
            lv[t] = 1 if t in known else 2
    s.delete()
    return lv


def decisive_positions(case, seq, culprit) -> dict[int, list[int]]:
    """For each non-culprit j: positions (0-based) of reports that alone rule j out."""
    ri, ti = case.incident
    enc = Encoder(case)
    s = Solver(name=SOLVER, bootstrap_with=enc.background())
    acts = []
    for f in seq:
        enc.top += 1
        a = enc.top
        for con in compile_fragment(case, f):
            for cl in enc.encode(con):
                s.add_clause([-a] + cl)
        acts.append(a)
    out = {j: [i for i, a in enumerate(acts) if not s.solve(assumptions=[a, enc.x(j, ri, ti)])]
           for j in range(case.S) if j != culprit}
    s.delete()
    return out


def case_labels(cj: dict) -> list[dict]:
    """One label row per ladder point of a Stage 1 case file."""
    world, frags = load_case(cj)
    case = world.case
    enc = Encoder(case)
    ri, ti = case.incident
    culprit, snap = cj["culprit"], cj["snap"]
    dec = decisive_positions(case, frags[:cj["n_pool"]], culprit)
    firsts = [min(p) + 1 if p else None for p in dec.values()]
    single = None if None in firsts else max(firsts)
    snap_by = "single" if single is not None and single <= snap else "combination"
    paths = all_paths(case)
    rows = []
    for p in cj["points"]:
        k = p["k"]
        cons = compile_all(case, frags[:k])
        depth = up_depth(case, cons)
        row = {"labels_version": LABELS_VERSION, "case_id": cj["id"], "k": k,
               "offset": p["offset"], "width": cj["width"], "snap": snap, "snap_by": snap_by,
               "amplification": (single / snap) if single else None}
        targets = {}
        for i, (s_, r, t, c) in enumerate(p["statements"]):
            if c in "CI":
                v = enc.x(s_, r, t)
                targets[i] = v if c == "C" else -v
        if len(p["culprits"]) == 1:
            c0 = p["culprits"][0]
            negs = [depth.get(-enc.x(j, ri, ti)) for j in range(case.S) if j != c0]
            row["culprit_depth"] = None if None in negs else max(negs)
            lv = level_table(case, cons, list(targets.values()) + [enc.x(c0, ri, ti)])
            row["culprit_level"] = lv[enc.x(c0, ri, ti)]
        else:
            lv = level_table(case, cons, list(targets.values())) if targets else {}
            n = {s_: count_accounts(case, cons + [((s_, ((ri, ti, True),)),)], paths)
                 for s_ in p["culprits"]}
            tot = sum(n.values())
            row["posterior"] = {case.names[s_]: c / tot for s_, c in n.items()}
            row["p_max"] = max(row["posterior"].values())
            row["n_possible"] = len(p["culprits"])
        stmts = []
        for i, (s_, r, t, c) in enumerate(p["statements"]):
            st = {"i": i, "cls": c}
            if c in "CI":
                st["level"] = lv[targets[i]]
                st["depth"] = depth.get(targets[i])
            else:
                st["p_true"] = count_accounts(case, cons + [((s_, ((r, t, True),)),)], paths) / p["n_accounts"]
            stmts.append(st)
        row["statements"] = stmts
        rows.append(row)
    return rows


def labels_path(root: pathlib.Path, split: str) -> pathlib.Path:
    return root / "data" / "stage1" / f"labels-{split}.jsonl"


def load_labels(root: pathlib.Path, split: str, log=print) -> dict[tuple[str, int], dict]:
    """Labels keyed by (case_id, k); built from the case files and cached if missing or stale."""
    path = labels_path(root, split)
    if path.exists():
        rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
        if rows and all(r.get("labels_version") == LABELS_VERSION for r in rows):
            return {(r["case_id"], r["k"]): r for r in rows}
    files = sorted((root / "data" / "stage1" / split).glob("*.json"))
    if not files:
        raise FileNotFoundError(f"no Stage 1 {split} cases: build them with scripts/build_stage1.py")
    log(f"building Stage 1 {split} labels for {len(files)} cases (a few minutes, CPU only)...")
    rows = [r for f in files for r in case_labels(json.loads(f.read_text()))]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return {(r["case_id"], r["k"]): r for r in rows}


def depth_band(d) -> str:
    if d is None:
        return "none"
    return "0-1" if d <= 1 else "2-3" if d <= 3 else "4-6" if d <= 6 else "7+"


DEPTH_BANDS = ("0-1", "2-3", "4-6", "7+", "none")
