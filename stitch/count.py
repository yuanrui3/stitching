"""Exact count of consistent accounts (Stage 1), independent of the SAT encoding.

An account is one path per suspect. Constraints touching a single suspect filter
that suspect's path set. Constraints touching several suspects (sightings and
movements whose description fits 2-3 people) and the incident's exactly-one rule
are handled by dynamic programming over suspects: the state is the set of
still-open multi-suspect constraints already satisfied, plus how many suspects
stand in the incident cell. A constraint leaves the state once its last suspect
is processed (it must be satisfied by then). The result is an exact integer.

Cross-checked against blocking-clause enumeration in tests/.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from .fragments import Constraint
from .world import Case


def all_paths(case: Case) -> list[tuple[int, ...]]:
    paths = [(r,) for r in range(case.R)]
    for _ in range(case.T - 1):
        paths = [p + (r2,) for p in paths for r2 in case.closed_nbrs(p[-1])]
    return paths


def _holds(path, lits) -> bool:
    return all((path[t] == r) == pos for r, t, pos in lits)


def count_accounts(case: Case, cons: list[Constraint], paths=None) -> int:
    paths = paths if paths is not None else all_paths(case)
    S = case.S
    unary = defaultdict(list)
    multi: list[Constraint] = []
    for con in cons:
        who = {s for s, _ in con}
        if len(who) == 1:
            unary[next(iter(who))].append(con)
        else:
            multi.append(con)
    domains = [[p for p in paths if all(any(_holds(p, l) for _, l in con) for con in unary[s])]
               for s in range(S)]
    if any(not d for d in domains):
        return 0
    last = [max(s for s, _ in con) for con in multi]
    finish = [0] * S
    for j, s in enumerate(last):
        finish[s] |= 1 << j
    ri, ti = case.incident
    groups = []
    for s in range(S):
        mine = [(j, [l for s2, l in con if s2 == s]) for j, con in enumerate(multi)]
        mine = [(j, ls) for j, ls in mine if ls]
        g = Counter()
        for p in domains[s]:
            m = 0
            for j, ls in mine:
                if any(_holds(p, l) for l in ls):
                    m |= 1 << j
            g[(m, int(p[ti] == ri))] += 1
        groups.append(list(g.items()))
    states = {(0, 0): 1}
    for s in range(S):
        fin = finish[s]
        new: dict = defaultdict(int)
        for (m, inc), c in states.items():
            for (pm, pinc), mult in groups[s]:
                ni = inc + pinc
                if ni > 1:
                    continue
                nm = m | pm
                if nm & fin != fin:
                    continue
                new[(nm & ~fin, ni)] += c * mult
        states = new
    return sum(c for (m, inc), c in states.items() if inc == 1)
