"""Stage 2: the street. About 30 people, 12 places, 20 steps, up to 3,000 reports.

A world is generated as in Stage 1 (random walks; the incident is a (place, step) cell
with exactly one person in it), with two more visible features (hair, bag) so that
partial descriptions can fit exactly 1, 2 or 3 of 30 people.

Items: the size dial. For each size N (100, 300, 1,000, 3,000) the reader gets N true
reports, built so that the case settles exactly at report N:
  1. Order the world's distinct true clauses at random and find the first prefix
     that settles the culprit.
  2. Shrink that prefix to a minimal settling set M (greedy removal in random order):
     every member of M is needed, so M minus any one member is unsettled.
  3. Pick one member L of M to come last (the same L at every size: one needle).
  4. Fill M - {L} up to N - 1 reports with further true clauses in random order,
     skipping any that would settle the case early. When the distinct clauses run
     out, repeat reports (the same fact from another witness, reworded) fill the rest.
  5. Shuffle the N - 1 reports and put L last.
So report N settles the case and N - 1 reports do not. Each size is asked at N - 1
("not yet settled": the right verdict is "undetermined") and at N (settled).
"""
from __future__ import annotations

import random

from pysat.solvers import Solver

from .fragments import Fragment, clause_pool
from .sat import SOLVER, Encoder
from .world import Case, World

PLACE_POOL = ["bakery", "chemist", "newsagent", "laundrette", "cafe", "library", "square",
              "garage", "market", "bank", "florist", "butcher", "station", "park", "pub", "cinema"]
NAME_POOL2 = ["Abel", "Brin", "Cleo", "Dara", "Eli", "Faye", "Gus", "Hana", "Ivo", "Jude", "Kai",
              "Lena", "Milo", "Nora", "Otto", "Pia", "Quin", "Rosa", "Saul", "Tess", "Uma", "Vic",
              "Wren", "Xan", "Yves", "Zia", "Ansel", "Bea", "Cyril", "Dov", "Edda", "Finn",
              "Greta", "Hugo", "Isla", "Joss", "Kit", "Lou", "Maud", "Ned"]
KEYS2 = ("height", "coat", "hat", "hair", "bag")
VALUES2 = {"height": ("tall", "short"), "coat": ("red", "blue", "green", "black"),
           "hat": ("yes", "no"), "hair": ("dark", "fair", "grey"), "bag": ("yes", "no")}
S2, R2, T2 = 30, 12, 20
SIZES = (100, 300, 1000, 3000)
SPLIT_SEED_BASE2 = {"dev": 0, "test": 100_000}


def _plan(rng: random.Random, R: int, extra: int) -> tuple[frozenset[int], ...]:
    adj = [set() for _ in range(R)]
    order = list(range(R))
    rng.shuffle(order)
    for i in range(1, R):
        a, b = order[i], order[rng.randrange(i)]
        adj[a].add(b)
        adj[b].add(a)
    non = [(a, b) for a in range(R) for b in range(a + 1, R) if b not in adj[a]]
    for a, b in rng.sample(non, extra):
        adj[a].add(b)
        adj[b].add(a)
    return tuple(frozenset(x) for x in adj)


def _attrs(rng: random.Random, S: int) -> tuple:
    import itertools
    combos = list(itertools.product(*(VALUES2[k] for k in KEYS2)))
    for _ in range(10_000):
        chosen = rng.sample(combos, S)
        attrs = tuple(tuple(zip(KEYS2, c)) for c in chosen)
        probe = Case(("",) * S, attrs, ("",), (frozenset(),), frozenset(), 1, (0, 0))
        if all(probe.descriptions(s, w) for s in range(S) for w in (1, 2, 3)):
            return attrs
    raise RuntimeError("no attribute assignment gives every width to everyone")


def make_street_world(seed: int, S: int = S2, R: int = R2, T: int = T2,
                      p_stay: float = 0.4) -> World:
    rng = random.Random(f"stage2-world-{seed}")
    rooms = tuple(rng.sample(PLACE_POOL, R))
    names = tuple(rng.sample(NAME_POOL2, S))
    adj = _plan(rng, R, extra=R // 3)
    attrs = _attrs(rng, S)
    lo, hi = T // 4, T - T // 4            # incident in the middle half of the day
    while True:
        paths = []
        for _ in range(S):
            p = [rng.randrange(R)]
            for _ in range(T - 1):
                cur = p[-1]
                p.append(cur if rng.random() < p_stay else rng.choice(sorted(adj[cur])))
            paths.append(tuple(p))
        cands = [(r, t) for t in range(lo, hi) for r in range(R)
                 if sum(paths[s][t] == r for s in range(S)) == 1]
        if cands:
            incident = rng.choice(cands)
            break
    case = Case(names, attrs, rooms, adj, frozenset(range(R)), T, incident, setting="street")
    return World(seed, case, tuple(paths))


class _Oracle:
    """Incremental SAT with one activation literal per clause group, for settle checks."""

    def __init__(self, case: Case, culprit: int):
        self.enc = Encoder(case)
        self.solver = Solver(name=SOLVER, bootstrap_with=self.enc.background())
        ri, ti = case.incident
        self.others = [self.enc.x(s, ri, ti) for s in range(case.S) if s != culprit]
        self.act: dict[int, int] = {}

    def add(self, gid: int, cons) -> int:
        self.enc.top += 1
        a = self.enc.top
        for con in cons:
            for cl in self.enc.encode(con):
                self.solver.add_clause([-a] + cl)
        self.act[gid] = a
        return a

    def possible_others(self, active: list[int], probe=None) -> int | None:
        """An activation-assumption set leaves some non-culprit possible: return its literal."""
        for x in (probe or self.others):
            if self.solver.solve(assumptions=active + [x]):
                return x
        return None

    def close(self):
        self.solver.delete()


def build_needle(world: World, width: int, rng: random.Random):
    """(groups, minimal settling set M as group ids, last L)."""
    case = world.case
    groups = clause_pool(world, width)
    from .fragments import compile_fragment
    orc = _Oracle(case, world.culprit)
    for g, frs in enumerate(groups):
        orc.add(g, compile_fragment(case, frs[0]))
    order = list(range(len(groups)))
    rng.shuffle(order)
    prefix: list[int] = []
    for g in order:                      # step 1: first settling prefix
        prefix.append(g)
        if orc.possible_others([orc.act[x] for x in prefix]) is None:
            break
    else:
        raise RuntimeError("the full pool does not settle the case")
    keep = list(prefix)                  # step 2: minimal settling subset
    for g in rng.sample(prefix, len(prefix)):
        trial = [x for x in keep if x != g]
        if orc.possible_others([orc.act[x] for x in trial]) is None:
            keep = trial
    last = rng.choice(keep)              # step 3
    orc.close()
    return groups, keep, last


def build_haystack(world: World, groups, needle: list[int], last: int, N: int,
                   rng: random.Random) -> list[Fragment]:
    """N reports: report N is the needle's last clause and settles the case; N - 1 do not."""
    case = world.case
    from .fragments import compile_fragment
    base = [g for g in needle if g != last]
    if len(base) + 1 > N:
        raise ValueError(f"minimal settling set has {len(needle)} clauses, more than N={N}")
    orc = _Oracle(case, world.culprit)
    for g, frs in enumerate(groups):
        orc.add(g, compile_fragment(case, frs[0]))
    chosen = list(base)
    active = [orc.act[g] for g in chosen]
    alive = list(orc.others)             # non-culprits not yet ruled out (a superset)
    taken = set(needle)
    for g in rng.sample(range(len(groups)), len(groups)):      # step 4
        if len(chosen) >= N - 1:
            break
        if g in taken:
            continue
        a = orc.act[g]
        x = orc.possible_others(active + [a], probe=alive)
        if x is None:
            continue                     # would settle the case early
        chosen.append(g)
        active.append(a)
        taken.add(g)
        alive = [x] + [y for y in alive if y != x]        # x is still possible: try it first
        if len(chosen) % 50 == 0:                            # drop the ruled-out now and then
            alive = [y for y in alive if orc.solver.solve(assumptions=active + [y])]
    orc.close()
    frags = [rng.choice(groups[g]) for g in chosen]
    while len(frags) < N - 1:            # repeats: same fact, another witness's wording
        frags.append(rng.choice(groups[rng.choice(chosen)]))
    rng.shuffle(frags)
    return frags + [rng.choice(groups[last])]


# ---- case files and items ---------------------------------------------------------------

def case_id2(split: str, seed: int, width: int) -> str:
    return f"s2-{split}-{seed:06d}-w{width}"


def build_case2(split: str, index: int, width: int, sizes=SIZES) -> dict:
    """One world at one width: a haystack per size, each asked at N - 1 and at N."""
    import math  # noqa: F401
    from .sat import TruthEngine
    from .tasks import sample_statements
    seed = SPLIT_SEED_BASE2[split] + index
    world = make_street_world(seed)
    case = world.case
    groups, needle, last = build_needle(world, width, random.Random(f"stage2-needle-{seed}-w{width}"))
    out_sizes = []
    for N in sizes:
        frags = build_haystack(world, groups, needle, last, N,
                               random.Random(f"stage2-hay-{seed}-w{width}-n{N}"))
        eng = TruthEngine(case)
        points = []
        for f in frags[:-1]:
            eng.add(f)
        for k in (N - 1, N):
            if k == N:
                eng.add(frags[-1])
            pt = eng.truth()
            assert pt.consistent and (len(pt.culprits) == 1) == (k == N)
            st = sample_statements(case, frags[:k], pt,
                                   random.Random(f"stage2-stmts-{seed}-w{width}-n{N}-k{k}"))
            points.append({"k": k, "offset": k - N, "culprits": pt.culprits, "status": pt.status,
                           "statements": [[*a, c] for a, c in st]})
        eng.close()
        n_distinct = len({repr(sorted(map(repr, f.to_json().items()))) for f in frags})
        out_sizes.append({"N": N, "fragments": [f.to_json() for f in frags],
                          "n_distinct_reports": n_distinct, "points": points})
    return {"id": case_id2(split, seed, width), "stage": 2, "split": split, "seed": seed,
            "width": width, "world": world.to_json(), "culprit": world.culprit,
            "n_pool": len(groups), "needle_size": len(needle), "sizes": out_sizes}


def iter_items2(case_json: dict, styles=("plain", "formal")):
    from .fragments import compile_all
    from .tasks import build_prompt
    world = World.from_json(case_json["world"])
    case = world.case
    for sz in case_json["sizes"]:
        frags = [Fragment.from_json(f) for f in sz["fragments"]]
        for p in sz["points"]:
            k = p["k"]
            statements = [((s, r, t), c) for s, r, t, c in p["statements"]]
            cons = compile_all(case, frags[:k])
            for style in styles:
                yield {
                    "item_id": f"{case_json['id']}-n{sz['N']:04d}-k{k:04d}-{style}",
                    "case_id": case_json["id"], "width": case_json["width"], "k": k,
                    "size": sz["N"], "offset": p["offset"], "snap": sz["N"], "style": style,
                    "log2_accounts": None, "n_culprits": len(p["culprits"]),
                    "prompt": build_prompt(case, frags[:k], statements, style),
                    "_case": case, "_culprit": case_json["culprit"], "_statements": statements,
                    "_cons": cons,
                }
