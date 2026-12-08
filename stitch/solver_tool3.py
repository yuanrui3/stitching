"""DRAFT of a compact solve-tool format ("solver3"), for Gate 2 decisions 2 and 3.

Not used by any run. scripts/run_models.py still uses `solver2` (stitch/solver_tool.py); this
module exists so that, if the owner approves the change at Gate 2, it can be tested on dev
worlds and frozen like solver2 was. Added 2026-12-07.

The model sends one line per report, numbered as the reports are numbered:
    17: Ansel@bakery@3 | Brin@bakery@3          one of these holds
    18: Ansel@bakery@3 & Ansel@cafe@4 | ...       a movement: both facts for one person
    19: !Ansel@library@5                          "not"
    20: nobody@park@5                             an absence: no one was there
A fact is Name@place@step (step counted from 1). "|" separates alternatives, "&" joins facts
about the same person within an alternative. Every report number from 1 to N must appear at
least once; the tool refuses a submission that leaves any out and names the missing numbers,
so a dropped report can no longer pass silently (a dropped constraint keeps the formula
satisfiable, so the solver itself could never notice).
"""
from __future__ import annotations

import re

from .fragments import Fragment, compile_fragment
from .solver_tool import InputError, run_tool, to_input
from .world import Case

TOOL_VERSION = "solver3-draft"
_LINE = re.compile(r"^\s*(\d+)\s*:\s*(.+?)\s*$")
_FACT = re.compile(r"^(!?)\s*([A-Za-z]+)\s*@\s*([A-Za-z]+)\s*@\s*(\d+)$")


def render_compact(case: Case, frags: list[Fragment]) -> list[str]:
    """The lines a perfect translator would send (used for sizing and tests)."""
    out = []
    for i, f in enumerate(frags, 1):
        if f.kind == "absence":
            out.append(f"{i}: nobody@{case.rooms[f.room]}@{f.t + 1}")
            continue
        (con,) = compile_fragment(case, f)
        alts = []
        for s, lits in con:
            alts.append(" & ".join(f"{'' if pos else '!'}{case.names[s]}@{case.rooms[r]}@{t + 1}"
                                   for r, t, pos in lits))
        out.append(f"{i}: " + " | ".join(alts))
    return out


def parse_lines(case: Case, lines: list, n_reports: int | None = None) -> list:
    """Lines -> constraints in the internal form. Raises InputError naming the first problem,
    or the report numbers that are missing when n_reports is given."""
    if not isinstance(lines, list):
        raise InputError("'lines' must be a list of strings")
    names = {n.lower(): i for i, n in enumerate(case.names)}
    rooms = {r.lower(): i for i, r in enumerate(case.rooms)}
    cons, seen = [], set()
    for k, line in enumerate(lines, 1):
        m = _LINE.match(str(line))
        if not m:
            raise InputError(f"line {k}: expected 'number: facts', got {str(line)[:60]!r}")
        rid, body = int(m.group(1)), m.group(2)
        seen.add(rid)
        nb = re.match(r"^nobody\s*@\s*([A-Za-z]+)\s*@\s*(\d+)$", body, re.I)
        if nb:
            r, t = _room(rooms, nb.group(1), k), _stepn(case, nb.group(2), k)
            cons.extend(((s, ((r, t, False),)),) for s in range(case.S))
            continue
        alts = []
        for alt in body.split("|"):
            by_person, lits = None, []
            for fact in alt.split("&"):
                fm = _FACT.match(fact.strip())
                if not fm:
                    raise InputError(f"line {k}: cannot read fact {fact.strip()[:40]!r}")
                neg, name, room, step = fm.groups()
                s = names.get(name.lower())
                if s is None:
                    raise InputError(f"line {k}: unknown person {name!r}")
                if by_person is not None and s != by_person:
                    raise InputError(f"line {k}: facts joined by '&' must be about one person")
                by_person = s
                lits.append((_room(rooms, room, k), _stepn(case, step, k), not neg))
            alts.append((by_person, tuple(lits)))
        cons.append(tuple(alts))
    if n_reports is not None:
        missing = [i for i in range(1, n_reports + 1) if i not in seen]
        if missing:
            shown = ", ".join(map(str, missing[:40])) + (" ..." if len(missing) > 40 else "")
            raise InputError(f"{len(missing)} report(s) missing: {shown}. Send every report.")
    return cons


def _room(rooms, name, k):
    r = rooms.get(name.lower())
    if r is None:
        raise InputError(f"line {k}: unknown place {name!r}")
    return r


def _stepn(case, v, k):
    t = int(v)
    if not 1 <= t <= case.T:
        raise InputError(f"line {k}: step {t} is outside 1..{case.T}")
    return t - 1


def run_tool3(case: Case, inp: dict, n_reports: int) -> tuple[dict, bool]:
    """Same answers as solver2's tool, from the compact input {"lines": [...], "queries": [...]}."""
    try:
        cons = parse_lines(case, inp.get("lines") if isinstance(inp, dict) else None, n_reports)
    except InputError as e:
        return {"error": str(e)}, True
    return run_tool(case, {**to_input(case, cons), "queries": inp.get("queries") or []})
