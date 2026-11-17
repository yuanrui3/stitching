"""Stage 1 closed-room worlds.

A `Case` is everything a reader is told (floor plan, suspects and their visible
attributes, the incident). A `World` is a case plus the hidden truth: where every
suspect was at every step. Fragments are generated from the world; ground truth
is computed from the case and fragments only, never from the hidden paths.

Indices are 0-based internally. Steps are shown to readers as 1..T.
"""
from __future__ import annotations

import itertools
import random
from dataclasses import dataclass, field

ROOM_POOL = [
    "atrium", "archive", "workshop", "chapel", "greenhouse", "pantry", "gallery",
    "cellar", "observatory", "laundry", "vestibule", "studio", "boathouse",
    "mezzanine", "scullery", "solarium",
]
NAME_POOL = [
    "Arlo", "Bexa", "Cato", "Dilys", "Emrik", "Fenn", "Galen", "Hollis", "Ines",
    "Jarek", "Kesia", "Lorne", "Mira", "Nils", "Odile", "Pim", "Quenby", "Rhys",
    "Sanne", "Tobin", "Una", "Vito", "Wynn", "Yara",
]
ATTR_KEYS = ("height", "coat", "hat")
ATTR_VALUES = {
    "height": ("tall", "short"),
    "coat": ("red", "blue", "green"),
    "hat": ("yes", "no"),
}

Desc = tuple[tuple[str, str], ...]  # e.g. (("height","tall"),("coat","red"))


@dataclass(frozen=True)
class Case:
    """What the reader is told. No hidden information."""
    names: tuple[str, ...]
    attrs: tuple[tuple[tuple[str, str], ...], ...]  # per suspect, ordered as ATTR_KEYS
    rooms: tuple[str, ...]
    adj: tuple[frozenset[int], ...]  # neighbours of each room (excluding itself)
    public: frozenset[int]
    T: int
    incident: tuple[int, int]  # (room, step)
    setting: str = "house"     # "house" (Stage 1) or "street" (Stage 2): wording only

    @property
    def S(self) -> int:
        return len(self.names)

    @property
    def R(self) -> int:
        return len(self.rooms)

    def attr(self, s: int) -> dict[str, str]:
        return dict(self.attrs[s])

    def fits(self, desc: Desc) -> list[int]:
        return [s for s in range(self.S) if all(self.attr(s)[k] == v for k, v in desc)]

    @property
    def attr_keys(self) -> tuple[str, ...]:
        """Attribute names in display order (Stage 1: height, coat, hat; Stage 2 adds more)."""
        return tuple(k for k, _ in self.attrs[0]) if self.attrs else ATTR_KEYS

    def descriptions(self, s: int, width: int) -> list[Desc]:
        """All non-empty partial descriptions of suspect s that fit exactly `width` suspects."""
        a = self.attr(s)
        out = []
        for n in range(1, len(self.attr_keys) + 1):
            for keys in itertools.combinations(self.attr_keys, n):
                d = tuple((k, a[k]) for k in keys)
                if len(self.fits(d)) == width:
                    out.append(d)
        return out

    def closed_nbrs(self, r: int) -> list[int]:
        return sorted(self.adj[r] | {r})

    def edges(self) -> list[tuple[int, int]]:
        return sorted({(min(a, b), max(a, b)) for a in range(self.R) for b in self.adj[a]})

    def to_json(self) -> dict:
        return {
            "names": list(self.names),
            "attrs": [dict(a) for a in self.attrs],
            "rooms": list(self.rooms),
            "edges": [list(e) for e in self.edges()],
            "public": sorted(self.public),
            "T": self.T,
            "incident": list(self.incident),
            **({"setting": self.setting} if self.setting != "house" else {}),
        }

    @staticmethod
    def from_json(d: dict) -> "Case":
        R = len(d["rooms"])
        adj = [set() for _ in range(R)]
        for a, b in d["edges"]:
            adj[a].add(b)
            adj[b].add(a)
        return Case(
            names=tuple(d["names"]),
            attrs=tuple(tuple(a.items()) for a in d["attrs"]),
            rooms=tuple(d["rooms"]),
            adj=tuple(frozenset(x) for x in adj),
            public=frozenset(d["public"]),
            T=d["T"],
            incident=tuple(d["incident"]),
            setting=d.get("setting", "house"),
        )


@dataclass(frozen=True)
class World:
    seed: int
    case: Case
    paths: tuple[tuple[int, ...], ...]  # paths[s][t] = room

    @property
    def culprit(self) -> int:
        r, t = self.case.incident
        (c,) = [s for s in range(self.case.S) if self.paths[s][t] == r]
        return c

    def occupants(self, r: int, t: int) -> list[int]:
        return [s for s in range(self.case.S) if self.paths[s][t] == r]

    def to_json(self) -> dict:
        return {"seed": self.seed, "case": self.case.to_json(), "paths": [list(p) for p in self.paths]}

    @staticmethod
    def from_json(d: dict) -> "World":
        return World(d["seed"], Case.from_json(d["case"]), tuple(tuple(p) for p in d["paths"]))


def _floor_plan(rng: random.Random, R: int) -> tuple[frozenset[int], ...]:
    adj = [set() for _ in range(R)]
    order = list(range(R))
    rng.shuffle(order)
    for i in range(1, R):  # random spanning tree
        a, b = order[i], order[rng.randrange(i)]
        adj[a].add(b)
        adj[b].add(a)
    non_edges = [(a, b) for a in range(R) for b in range(a + 1, R) if b not in adj[a]]
    for a, b in rng.sample(non_edges, min(len(non_edges), rng.randint(1, 2))):
        adj[a].add(b)
        adj[b].add(a)
    return tuple(frozenset(x) for x in adj)


def _attributes(rng: random.Random, S: int) -> tuple:
    combos = list(itertools.product(*(ATTR_VALUES[k] for k in ATTR_KEYS)))
    while True:
        chosen = rng.sample(combos, S)
        attrs = tuple(tuple(zip(ATTR_KEYS, c)) for c in chosen)
        probe = Case(("",) * S, attrs, ("",), (frozenset(),), frozenset(), 1, (0, 0))
        if all(probe.descriptions(s, w) for s in range(S) for w in (1, 2, 3)):
            return attrs


def make_world(seed: int, S: int = 5, R: int = 5, T: int = 5, p_stay: float = 0.35,
               n_public: int = 3) -> World:
    """Deterministic in `seed`. Rejection-samples until the incident has exactly one occupant."""
    rng = random.Random(f"stage1-world-{seed}")
    rooms = tuple(rng.sample(ROOM_POOL, R))
    names = tuple(rng.sample(NAME_POOL, S))
    adj = _floor_plan(rng, R)
    public = frozenset(rng.sample(range(R), n_public))
    attrs = _attributes(rng, S)
    while True:
        paths = []
        for _ in range(S):
            p = [rng.randrange(R)]
            for _ in range(T - 1):
                cur = p[-1]
                p.append(cur if rng.random() < p_stay else rng.choice(sorted(adj[cur])))
            paths.append(tuple(p))
        cands = [(r, t) for t in range(T) for r in sorted(public)
                 if sum(paths[s][t] == r for s in range(S)) == 1]
        if cands:
            incident = rng.choice(cands)
            break
    case = Case(names, attrs, rooms, adj, public, T, incident)
    return World(seed, case, tuple(paths))
