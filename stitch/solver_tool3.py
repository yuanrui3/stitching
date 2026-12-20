"""The compact solve-tool format ("solver3"), Gate 2 decisions 2 and 3 (owner's go-ahead
2026-12-18). Drafted 2026-12-07 as "solver3-draft"; it is tested on dev worlds and frozen
before any test item, as solver2 was. scripts/run_models.py uses it with --tool solver3.

The model sends one line per report, numbered as the reports are numbered:
    17: Ansel@bakery@3 | Brin@bakery@3          one of these holds
    18: Ansel@bakery@3 & Ansel@cafe@4 | ...       a movement: both facts for one person
    19: !Ansel@library@5                          "not"
    20: nobody@park@5                             an absence: no one was there
    21: !nobody@park@5                            someone was there
A fact is Name@place@step (step counted from 1). "|" separates alternatives, "&" joins facts
about the same person within an alternative. Every report number from 1 to N must appear at
least once; the tool refuses a submission that leaves any out and names the missing numbers,
so a dropped report can no longer pass silently (a dropped constraint keeps the formula
satisfiable, so the solver itself could never notice).
"""
from __future__ import annotations

import re

from .fragments import Fragment, compile_fragment
from .solver_tool import TOOL_NAME, InputError, run_tool, to_input
from .world import Case

TOOL_VERSION = "solver3b"

TOOL_DESCRIPTION = (
    "Exact solver for this case. It already knows the suspects, the places and the routes "
    "between them, that each suspect is in exactly one place at each step and can only stay or "
    "move to a neighbouring place between steps, and the incident rule. You give it the reports, "
    "one line per report, plus any facts you want checked.\n"
    "Write each report as its number, a colon, then the report as facts. A fact is "
    "Name@place@step (steps counted from 1); put ! in front of a fact for \"not\". Separate "
    "alternatives with |: the line holds if at least one alternative holds. Join facts with &: "
    "all of them must hold (in a line with |, & joins facts about one suspect only). A report that could be about several suspects "
    "becomes one alternative per suspect it could be about. A report that nobody was at a place "
    "at a step is written nobody@place@step, and that someone was there !nobody@place@step. Several lines may share a number when a report needs "
    "more than one line. Examples: \"17: Ansel@bakery@3 | Brin@bakery@3\", "
    "\"18: Ansel@bakery@3 & Ansel@cafe@4\", \"19: !Ansel@library@5\", \"20: nobody@park@5\".\n"
    "Every report number must appear: the tool refuses a submission that leaves any out and names "
    "the missing numbers. It returns whether any account fits, which suspects could be the "
    "culprit, the status of each queried fact (certain, impossible or open), and one example "
    "account. It keeps nothing between calls: send every line every time.")

SOLVER_PROMPT_NOTE = (
    "\n\nYou have one tool, `solve`: an exact solver for this case. There are {n} numbered "
    "reports above. Write every one of them as a line (leave none out), call the tool with all "
    "the lines and with the statements S1 to S12 as queries, check the result, and then reply "
    "with the JSON object described above.")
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
        nb = re.match(r"^(!?)\s*nobody\s*@\s*([A-Za-z]+)\s*@\s*(\d+)$", body, re.I)
        if nb:
            r, t = _room(rooms, nb.group(2), k), _stepn(case, nb.group(3), k)
            if nb.group(1):   # someone was there: one alternative per suspect
                cons.append(tuple((s, ((r, t, True),)) for s in range(case.S)))
            else:             # nobody was there: no suspect was
                cons.extend(((s, ((r, t, False),)),) for s in range(case.S))
            continue
        if "|" not in body and "&" in body:
            facts = [_fact(names, rooms, case, f, k) for f in body.split("&")]
            if len({s for s, _ in facts}) > 1:
                # one alternative about several people: each fact is its own constraint
                cons.extend(((s, (lit,)),) for s, lit in facts)
                continue
        alts = []
        for alt in body.split("|"):
            by_person, lits = None, []
            for fact in alt.split("&"):
                s, lit = _fact(names, rooms, case, fact, k)
                if by_person is not None and s != by_person:
                    raise InputError(f"line {k}: in a line with '|', facts joined by '&' must be "
                                     "about one person")
                by_person = s
                lits.append(lit)
            alts.append((by_person, tuple(lits)))
        cons.append(tuple(alts))
    if n_reports is not None:
        missing = [i for i in range(1, n_reports + 1) if i not in seen]
        if missing:
            shown = ", ".join(map(str, missing[:40])) + (" ..." if len(missing) > 40 else "")
            raise InputError(f"{len(missing)} report(s) missing: {shown}. Send every report.")
    return cons


def _fact(names, rooms, case, fact, k):
    fm = _FACT.match(fact.strip())
    if not fm:
        raise InputError(f"line {k}: cannot read fact {fact.strip()[:40]!r}")
    neg, name, room, step = fm.groups()
    s = names.get(name.lower())
    if s is None:
        raise InputError(f"line {k}: unknown person {name!r}")
    return s, (_room(rooms, room, k), _stepn(case, step, k), not neg)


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


def tool_schema(case: Case) -> dict:
    query = {"type": "object",
             "properties": {"suspect": {"type": "string", "enum": list(case.names)},
                            "room": {"type": "string", "enum": list(case.rooms)},
                            "step": {"type": "integer", "description": f"1 to {case.T}"}},
             "required": ["suspect", "room", "step"], "additionalProperties": False}
    return {"type": "object",
            "properties": {"lines": {"type": "array", "items": {"type": "string"},
                                     "description": "one line per report: 'number: facts'"},
                           "queries": {"type": "array", "items": query}},
            "required": ["lines", "queries"], "additionalProperties": False}


def anthropic_tool(case: Case) -> dict:
    return {"name": TOOL_NAME, "description": TOOL_DESCRIPTION, "input_schema": tool_schema(case)}


def gemini_tool(case: Case) -> dict:
    return {"functionDeclarations": [{"name": TOOL_NAME, "description": TOOL_DESCRIPTION,
                                      "parametersJsonSchema": tool_schema(case)}]}


def translation_diff3(case: Case, inp: dict, truth_cons: list) -> dict:
    """solver2's syntactic comparison, for a compact submission (no coverage check here:
    missing reports show up as missing constraints)."""
    from .solver_tool import translation_diff
    try:
        cons = parse_lines(case, inp.get("lines") if isinstance(inp, dict) else None)
    except InputError as e:
        return {"error": str(e)}
    return translation_diff(case, to_input(case, cons), truth_cons)
