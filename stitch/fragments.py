"""Fragments: what witnesses report, and how each compiles to constraints.

A *constraint* is a disjunction of per-suspect conjunctions:
    Constraint = tuple[Disjunct, ...]       at least one disjunct holds
    Disjunct   = (s, ((r, t, positive), ...)) all literals about suspect s hold

This "OR over suspects of AND over that suspect's atoms" form covers every
fragment type and is what both the CNF encoder and the exact counter consume.
A sighting whose description fits w suspects is a w-literal clause; an alibi is
a unit clause; an absence is S negative unit clauses.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from .world import Case, Desc, World

Lit = tuple[int, int, bool]  # (room, step, positive)
Disjunct = tuple[int, tuple[Lit, ...]]
Constraint = tuple[Disjunct, ...]

KINDS = ("sighting", "movement", "absence", "alibi")


@dataclass(frozen=True)
class Fragment:
    kind: str
    t: int                # step (0-based); for movement, the step before the move
    room: int             # sighting/absence/alibi room; movement origin
    room2: int = -1       # movement destination
    desc: Desc = ()       # sighting/movement description
    who: int = -1         # alibi suspect
    witness: int = -1     # Stage 3 only

    def to_json(self) -> dict:
        d = {"kind": self.kind, "t": self.t, "room": self.room}
        if self.kind == "movement":
            d["room2"] = self.room2
        if self.desc:
            d["desc"] = [list(p) for p in self.desc]
        if self.kind == "alibi":
            d["who"] = self.who
        if self.witness >= 0:
            d["witness"] = self.witness
        return d

    @staticmethod
    def from_json(d: dict) -> "Fragment":
        return Fragment(d["kind"], d["t"], d["room"], d.get("room2", -1),
                        tuple(tuple(p) for p in d.get("desc", [])), d.get("who", -1),
                        d.get("witness", -1))


def compile_fragment(case: Case, f: Fragment) -> list[Constraint]:
    if f.kind == "sighting":
        return [tuple((s, ((f.room, f.t, True),)) for s in case.fits(f.desc))]
    if f.kind == "movement":
        return [tuple((s, ((f.room, f.t, True), (f.room2, f.t + 1, True)))
                      for s in case.fits(f.desc))]
    if f.kind == "absence":
        return [((s, ((f.room, f.t, False),)),) for s in range(case.S)]
    if f.kind == "alibi":
        return [((f.who, ((f.room, f.t, True),)),)]
    raise ValueError(f.kind)


def compile_all(case: Case, frags: list[Fragment]) -> list[Constraint]:
    out: list[Constraint] = []
    for f in frags:
        out.extend(compile_fragment(case, f))
    return out


def fragment_width(case: Case, f: Fragment) -> int:
    """Number of suspects the fragment could be about (1 for alibis; S for absences)."""
    if f.kind in ("sighting", "movement"):
        return len(case.fits(f.desc))
    return 1 if f.kind == "alibi" else case.S


def true_fragment_pool(world: World, width: int) -> dict[str, list[Fragment]]:
    """Every true fragment of each kind at the given erasure width.

    Sighting and movement descriptions fit exactly `width` suspects. Nothing may
    mention the incident cell (room, step): a direct sighting there would hand
    over the answer, so the culprit can only be found by elimination.
    """
    case = world.case
    ri, ti = case.incident
    pool: dict[str, set[Fragment]] = {k: set() for k in KINDS}
    for s in range(case.S):
        for t in range(case.T):
            r = world.paths[s][t]
            if (r, t) == (ri, ti):
                continue
            pool["alibi"].add(Fragment("alibi", t, r, who=s))
            for d in case.descriptions(s, width):
                pool["sighting"].add(Fragment("sighting", t, r, desc=d))
            if t + 1 < case.T:
                r2 = world.paths[s][t + 1]
                if r2 != r and (r2, t + 1) != (ri, ti):
                    for d in case.descriptions(s, width):
                        pool["movement"].add(Fragment("movement", t, r, room2=r2, desc=d))
    for t in range(case.T):
        for r in range(case.R):
            if not world.occupants(r, t):
                pool["absence"].add(Fragment("absence", t, r))
    return {k: sorted(v, key=lambda f: repr(f)) for k, v in pool.items()}


def clause_key(case: Case, f: Fragment) -> frozenset:
    """Fragments with the same key are logically identical (same compiled constraints)."""
    return frozenset(compile_fragment(case, f))


def clause_pool(world: World, width: int) -> list[list[Fragment]]:
    """True fragments grouped into logically distinct clauses.

    Each group holds every wording of one clause (e.g. at width 1 an alibi and a
    sighting of the same person in the same cell; at width 2 two descriptions
    that fit the same pair). Groups are in a canonical order.
    """
    groups: dict[frozenset, list[Fragment]] = {}
    for kind_frags in true_fragment_pool(world, width).values():
        for f in kind_frags:
            groups.setdefault(clause_key(world.case, f), []).append(f)
    return [groups[k] for k in sorted(groups, key=lambda k: repr(sorted(map(repr, k))))]


def sample_sequence(world: World, width: int, rng: random.Random,
                    min_len: int = 0) -> list[Fragment]:
    """Every distinct true clause once, in uniformly random order, each in a random wording.

    If `min_len` exceeds the number of distinct clauses, the list is extended with
    repeat reports (a clause drawn uniformly with replacement, worded afresh).
    The full list always determines the culprit: it contains a fact placing every
    non-culprit somewhere other than the incident cell at the incident step.
    """
    groups = clause_pool(world, width)
    order = list(range(len(groups)))
    rng.shuffle(order)
    seq = [rng.choice(groups[i]) for i in order]
    while len(seq) < min_len:
        seq.append(rng.choice(rng.choice(groups)))
    return seq
