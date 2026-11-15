"""CNF encoding and solver-exact ground truth for Stage 1.

Variables x(s,r,t) = "suspect s is in room r at step t". World rules:
  * each suspect is in exactly one room at each step;
  * between steps a suspect stays or moves to an adjacent room;
  * exactly one suspect is in the incident room at the incident step.
Fragment constraints are added on top (see fragments.py).

Ground truth per prefix k (fragments 1..k):
  consistent  - is there any account at all
  status      - every atom x(s,r,t) is Certain / Impossible / Open
  culprits    - suspects who are the culprit in at least one account
  snap        - first k at which exactly one culprit remains
Exact account counts come from count.py (an independent method).
"""
from __future__ import annotations

from dataclasses import dataclass

from pysat.solvers import Solver

from .fragments import Constraint, Fragment, compile_fragment
from .world import Case

SOLVER = "g4"  # Glucose 4 via pysat; incremental with assumptions


class Encoder:
    def __init__(self, case: Case):
        self.case = case
        self.nx = case.S * case.R * case.T
        self.top = self.nx

    def x(self, s: int, r: int, t: int) -> int:
        c = self.case
        return 1 + (s * c.T + t) * c.R + r

    def atom(self, v: int) -> tuple[int, int, int]:
        c = self.case
        v -= 1
        r = v % c.R
        v //= c.R
        t = v % c.T
        s = v // c.T
        return s, r, t

    def atoms(self):
        c = self.case
        for s in range(c.S):
            for t in range(c.T):
                for r in range(c.R):
                    yield (s, r, t)

    def background(self) -> list[list[int]]:
        c, x = self.case, self.x
        cl: list[list[int]] = []
        for s in range(c.S):
            for t in range(c.T):
                cl.append([x(s, r, t) for r in range(c.R)])
                for a in range(c.R):
                    for b in range(a + 1, c.R):
                        cl.append([-x(s, a, t), -x(s, b, t)])
                if t + 1 < c.T:
                    for r in range(c.R):
                        cl.append([-x(s, r, t)] + [x(s, r2, t + 1) for r2 in c.closed_nbrs(r)])
        ri, ti = c.incident
        cl.append([x(s, ri, ti) for s in range(c.S)])
        for a in range(c.S):
            for b in range(a + 1, c.S):
                cl.append([-x(a, ri, ti), -x(b, ri, ti)])
        return cl

    def lit(self, s: int, lit) -> int:
        r, t, pos = lit
        v = self.x(s, r, t)
        return v if pos else -v

    def encode(self, con: Constraint) -> list[list[int]]:
        """Disjunction of conjunctions -> CNF, with one-way aux vars for multi-literal disjuncts.

        One-way (y -> conj) is enough: it preserves satisfiability and the set of
        x-projections of models, which is all ground truth needs.
        """
        clause, extra = [], []
        for s, lits in con:
            if len(lits) == 1:
                clause.append(self.lit(s, lits[0]))
            else:
                self.top += 1
                y = self.top
                clause.append(y)
                for l in lits:
                    extra.append([-y, self.lit(s, l)])
        return [clause] + extra


@dataclass
class PrefixTruth:
    k: int
    consistent: bool
    status: str            # one char per atom, index = x(s,r,t)-1: 'C', 'I' or 'O'
    culprits: list[int]    # possible culprits

    def atom_status(self, enc: Encoder, s: int, r: int, t: int) -> str:
        return self.status[enc.x(s, r, t) - 1]


def satisfies(case: Case, cons: list[Constraint], timetable: list[list[int]]) -> bool:
    """Direct check (no solver) that a timetable obeys world rules and constraints."""
    if len(timetable) != case.S or any(len(p) != case.T for p in timetable):
        return False
    for p in timetable:
        if any(not (0 <= r < case.R) for r in p):
            return False
        if any(p[t + 1] not in case.closed_nbrs(p[t]) for t in range(case.T - 1)):
            return False
    ri, ti = case.incident
    if sum(timetable[s][ti] == ri for s in range(case.S)) != 1:
        return False
    for con in cons:
        if not any(all((timetable[s][t] == r) == pos for r, t, pos in lits) for s, lits in con):
            return False
    return True


class TruthEngine:
    """Incremental solver over growing prefixes of one fragment list."""

    def __init__(self, case: Case):
        self.case = case
        self.enc = Encoder(case)
        self.solver = Solver(name=SOLVER, bootstrap_with=self.enc.background())
        self.k = 0
        self.settled: dict[int, str] = {}  # atoms already Certain/Impossible stay so (monotone)
        self.ok = True

    def close(self):
        self.solver.delete()

    def add_constraints(self, cons: list[Constraint]):
        for con in cons:
            for cl in self.enc.encode(con):
                self.solver.add_clause(cl)

    def add(self, f: Fragment):
        self.add_constraints(compile_fragment(self.case, f))
        self.k += 1

    def model_timetable(self) -> list[list[int]] | None:
        if not self.solver.solve():
            return None
        m = set(v for v in self.solver.get_model() if v > 0)
        c = self.case
        return [[next(r for r in range(c.R) if self.enc.x(s, r, t) in m) for t in range(c.T)]
                for s in range(c.S)]

    def truth(self) -> PrefixTruth:
        nx = self.enc.nx
        if not self.ok or not self.solver.solve():
            self.ok = False
            return PrefixTruth(self.k, False, "", [])
        seen_t = [False] * (nx + 1)
        seen_f = [False] * (nx + 1)

        def absorb(model):
            for v in model:
                if abs(v) <= nx:
                    if v > 0:
                        seen_t[v] = True
                    else:
                        seen_f[-v] = True

        absorb(self.solver.get_model())
        status = []
        for v in range(1, nx + 1):
            if v in self.settled:
                status.append(self.settled[v])
                continue
            if seen_t[v] and seen_f[v]:
                status.append("O")
                continue
            probe = -v if seen_t[v] else v  # try to flip it
            if self.solver.solve(assumptions=[probe]):
                absorb(self.solver.get_model())
                status.append("O")
            else:
                st = "C" if seen_t[v] else "I"
                self.settled[v] = st
                status.append(st)
        st = "".join(status)
        ri, ti = self.case.incident
        culprits = [s for s in range(self.case.S) if st[self.enc.x(s, ri, ti) - 1] != "I"]
        return PrefixTruth(self.k, True, st, culprits)


def ground_truth(case: Case, frags: list[Fragment]) -> list[PrefixTruth]:
    """Truth at every prefix k = 0..len(frags)."""
    eng = TruthEngine(case)
    out = [eng.truth()]
    for f in frags:
        eng.add(f)
        out.append(eng.truth())
    eng.close()
    return out


def snap_point(truths: list[PrefixTruth]) -> int | None:
    for pt in truths:
        if pt.consistent and len(pt.culprits) == 1:
            return pt.k
    return None
