"""Witness-conflict labels for Stage 3 cases, from the case files only (no model output).

Fixed on 2026-11-19, before any model has seen a Stage 3 item. The theory is in
reports/math_notes.md, section 5.

Cons(X): the world rules plus the reports of the witnesses in X are satisfiable. It is
monotone (dropping witnesses never breaks consistency), so a set of witnesses is a
*minimal inconsistent set* (MIS) when it is inconsistent and every set with one witness
removed is consistent. With 6 witnesses all 63 subsets are checked directly.

Per case:
  mis            all minimal inconsistent witness sets
  blame          per witness, the Shapley inconsistency value of the MI measure:
                 sum over the MISes containing the witness of 1 / |MIS|
  self_refuting  witnesses whose own reports contradict each other (MIS of size 1)
  rho            per liar: fewest honest witnesses to drop before the liar's reports fit
                 (None if the liar contradicts themself)
  joint_only     some liar has rho < f + 1 (f = number of liars), so the case is identifiable
                 only through the joint condition of the uniqueness theorem
  route          the shallowest check that names exactly the true liars:
                   "none"         no liars
                   "self-check"   checking each witness alone
                   "pairwise"     the unique minimum hitting set of the MISes of size <= 2
                   "higher-order" needs conflicts among three or more witnesses
"""
from __future__ import annotations

import itertools
import json
import pathlib

from pysat.solvers import Solver

from .fragments import Fragment, compile_fragment
from .sat import SOLVER, Encoder
from .world import Case, World

LIAR_LABELS_VERSION = "W2"


class WitnessOracle:
    """Incremental SAT with one selector literal per witness."""

    def __init__(self, case: Case, reports: list[tuple[int, list]], n_witnesses: int):
        enc = Encoder(case)
        self.solver = Solver(name=SOLVER, bootstrap_with=enc.background())
        self.sel = {}
        for w in range(n_witnesses):
            enc.top += 1
            self.sel[w] = enc.top
        for w, cons in reports:
            for con in cons:
                for cl in enc.encode(con):
                    self.solver.add_clause([-self.sel[w]] + cl)
        self.n = n_witnesses
        self._memo: dict[frozenset, bool] = {}

    def consistent(self, keep) -> bool:
        key = frozenset(keep)
        if key not in self._memo:
            self._memo[key] = self.solver.solve(assumptions=[self.sel[w] for w in sorted(key)])
        return self._memo[key]

    def close(self):
        self.solver.delete()


def minimal_inconsistent_sets(orc: WitnessOracle) -> list[frozenset]:
    out = []
    for k in range(1, orc.n + 1):
        for X in itertools.combinations(range(orc.n), k):
            if not orc.consistent(X) and all(orc.consistent(set(X) - {w}) for w in X):
                out.append(frozenset(X))
    return out


def min_hitting_sets(family: list[frozenset], n: int) -> list[frozenset]:
    """All minimum-size sets of witnesses that meet every set in the family."""
    for k in range(n + 1):
        hits = [frozenset(H) for H in itertools.combinations(range(n), k)
                if all(set(H) & M for M in family)]
        if hits:
            return hits
    return []


def case_reports(cj: dict) -> tuple[Case, list[tuple[int, list]]]:
    case = World.from_json(cj["world"]).case
    return case, [(r["witness"], compile_fragment(case, Fragment.from_json(r))) for r in cj["reports"]]


def case_labels3(cj: dict) -> dict:
    case, reps = case_reports(cj)
    n = len(cj["witnesses"])
    liars = set(cj["liars"])
    honest = [w for w in range(n) if w not in liars]
    orc = WitnessOracle(case, reps, n)
    mis = minimal_inconsistent_sets(orc)
    blame = [sum(1 / len(M) for M in mis if w in M) for w in range(n)]
    self_ref = sorted(w for w in range(n) if frozenset([w]) in mis)
    rho = {}
    for a in sorted(liars):
        rho[a] = next((k for k in range(len(honest) + 1)
                       if any(orc.consistent([a] + [h for h in honest if h not in H])
                              for H in itertools.combinations(honest, k))), None)
    orc.close()
    f = len(liars)
    small = min_hitting_sets([M for M in mis if len(M) <= 2], n)
    if not liars:
        route = "none"
    elif set(self_ref) == liars:
        route = "self-check"
    elif small == [frozenset(liars)]:
        route = "pairwise"
    else:
        route = "higher-order"
    return {"labels_version": LIAR_LABELS_VERSION, "case_id": cj["id"], "n_liars": f,
            "width": cj["width"], "witnesses": cj["witnesses"], "liars": sorted(liars),
            "mis": [sorted(M) for M in mis],
            "max_mis": max((len(M) for M in mis), default=0), "blame": blame,
            "self_refuting": self_ref,
            "rho": {str(a): r for a, r in rho.items()},
            "joint_only": f > 0 and min((99 if r is None else r) for r in rho.values()) < f + 1,
            "route": route}


def load_labels3(root: pathlib.Path, split: str, log=print) -> dict[str, dict]:
    """Labels keyed by case_id; built from the case files and cached if missing or stale."""
    path = root / "data" / "stage3" / f"labels-{split}.jsonl"
    if path.exists():
        rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
        if rows and all(r.get("labels_version") == LIAR_LABELS_VERSION for r in rows):
            return {r["case_id"]: r for r in rows}
    files = sorted((root / "data" / "stage3" / split).glob("*.json"))
    if not files:
        raise FileNotFoundError(f"no Stage 3 {split} cases: build them with scripts/build_stage3.py")
    log(f"building Stage 3 {split} labels for {len(files)} cases...")
    rows = [case_labels3(json.loads(f.read_text())) for f in files]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return {r["case_id"]: r for r in rows}


def repair_valid(case: Case, reports: list[tuple[int, list]], n_witnesses: int, dropped) -> bool:
    """Do the reports of the witnesses not in `dropped` fit the rules and the incident?"""
    orc = WitnessOracle(case, reports, n_witnesses)
    try:
        return orc.consistent([w for w in range(n_witnesses) if w not in set(dropped)])
    finally:
        orc.close()
