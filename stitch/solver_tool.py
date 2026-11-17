"""The "with solver" arm: a `solve` tool that runs the reader's own translation of the
reports through the exact solver.

The tool already knows the case's fixed rules: the suspects, the rooms and corridors,
one room per suspect per step, moves only along corridors, and the incident. The reader
supplies only the reports, as constraints, and may ask about any facts. Every call is
kept with the answer, so the reader's translation can be compared constraint by
constraint with the parser's (prediction 3).

Constraint format (mirrors stitch.fragments.Constraint): a constraint holds if at least
one of its options holds; an option holds if all of its facts hold for its suspect; a
fact is "suspect in room at step" (holds=true) or its negation (holds=false).
"""
from __future__ import annotations

from .sat import TruthEngine
from .world import Case

TOOL_NAME = "solve"
TOOL_VERSION = "solver2"   # solver1 (dev only): no report count, no last-turn notice

TOOL_DESCRIPTION = (
    "Exact solver for this case. It already knows the suspects, the rooms and corridors, "
    "that each suspect is in exactly one room at each step and can only stay or move to a "
    "neighbouring room between steps, and the incident rule. You give it the reports, "
    "translated into constraints, plus any facts you want checked.\n"
    "A constraint holds if at least one of its options holds. An option names one suspect "
    "and lists facts that must all hold for that suspect; a fact is that suspect being in a "
    "room at a step (holds=true) or not being there (holds=false). A report that could be "
    "about several suspects becomes one constraint with one option per suspect it could be "
    "about; a report that says several things about the same person puts several facts in "
    "each option; a report that rules something out for everyone becomes one constraint per "
    "suspect.\n"
    "It returns whether any account fits, which suspects could be the culprit, the status "
    "of each queried fact (certain, impossible or open), and one example account. It keeps "
    "nothing between calls: send the full list of constraints every time.")

SOLVER_PROMPT_NOTE = (
    "\n\nYou have one tool, `solve`: an exact solver for this case. There are {n} numbered "
    "reports above. Translate every one of them into its constraints (leave none out), call "
    "the tool with all of them and with the statements S1 to S12 as queries, check the "
    "result, and then reply with the JSON object described above.")
LAST_TURN_NOTE = ("This is your last turn: do not call the tool again. Reply now with the "
                  "JSON object.")


def tool_schema(case: Case) -> dict:
    names, rooms = list(case.names), list(case.rooms)
    fact = {"type": "object",
            "properties": {"room": {"type": "string", "enum": rooms},
                           "step": {"type": "integer", "description": f"1 to {case.T}"},
                           "holds": {"type": "boolean"}},
            "required": ["room", "step", "holds"], "additionalProperties": False}
    option = {"type": "object",
              "properties": {"suspect": {"type": "string", "enum": names},
                             "facts": {"type": "array", "items": fact}},
              "required": ["suspect", "facts"], "additionalProperties": False}
    constraint = {"type": "object",
                  "properties": {"any_of": {"type": "array", "items": option}},
                  "required": ["any_of"], "additionalProperties": False}
    query = {"type": "object",
             "properties": {"suspect": {"type": "string", "enum": names},
                            "room": {"type": "string", "enum": rooms},
                            "step": {"type": "integer", "description": f"1 to {case.T}"}},
             "required": ["suspect", "room", "step"], "additionalProperties": False}
    return {"type": "object",
            "properties": {"constraints": {"type": "array", "items": constraint},
                           "queries": {"type": "array", "items": query}},
            "required": ["constraints", "queries"], "additionalProperties": False}


def anthropic_tool(case: Case) -> dict:
    return {"name": TOOL_NAME, "description": TOOL_DESCRIPTION, "input_schema": tool_schema(case)}


def gemini_tool(case: Case) -> dict:
    return {"functionDeclarations": [{"name": TOOL_NAME, "description": TOOL_DESCRIPTION,
                                      "parametersJsonSchema": tool_schema(case)}]}


class InputError(ValueError):
    pass


def _index(seq, value, what):
    try:
        return list(seq).index(value)
    except ValueError:
        raise InputError(f"unknown {what} {value!r}") from None


def _step(case: Case, v) -> int:
    if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= case.T:
        raise InputError(f"step must be an integer from 1 to {case.T}, got {v!r}")
    return v - 1


def to_constraints(case: Case, inp: dict) -> list:
    """The reader's constraints in the internal form ((s, ((r, t, pos), ...)), ...)."""
    cons = inp.get("constraints")
    if not isinstance(cons, list):
        raise InputError("'constraints' must be a list")
    out = []
    for n, c in enumerate(cons, 1):
        opts = c.get("any_of") if isinstance(c, dict) else None
        if not isinstance(opts, list) or not opts:
            raise InputError(f"constraint {n}: 'any_of' must be a non-empty list")
        dis = []
        for o in opts:
            if not isinstance(o, dict) or not isinstance(o.get("facts"), list) or not o["facts"]:
                raise InputError(f"constraint {n}: each option needs a suspect and at least one fact")
            s = _index(case.names, o.get("suspect"), "suspect")
            lits = []
            for f in o["facts"]:
                if not isinstance(f, dict) or not isinstance(f.get("holds"), bool):
                    raise InputError(f"constraint {n}: each fact needs room, step and holds (true/false)")
                lits.append((_index(case.rooms, f.get("room"), "room"), _step(case, f.get("step")),
                             f["holds"]))
            dis.append((s, tuple(lits)))
        out.append(tuple(dis))
    return out


def run_tool(case: Case, inp: dict) -> tuple[dict, bool]:
    """Returns (result, is_error)."""
    try:
        cons = to_constraints(case, inp)
        queries = []
        for q in inp.get("queries") or []:
            if not isinstance(q, dict):
                raise InputError("each query needs suspect, room and step")
            queries.append((q, _index(case.names, q.get("suspect"), "suspect"),
                            _index(case.rooms, q.get("room"), "room"), _step(case, q.get("step"))))
    except InputError as e:
        return {"error": str(e)}, True
    eng = TruthEngine(case)
    try:
        eng.add_constraints(cons)
        pt = eng.truth()
        tt = eng.model_timetable() if pt.consistent else None
    finally:
        eng.close()
    if not pt.consistent:
        return {"consistent": False, "possible_culprits": [],
                "queries": [{**q, "status": "no account"} for q, *_ in queries],
                "note": "No account satisfies the rules and these constraints."}, False
    label = {"C": "certain", "I": "impossible", "O": "open"}
    return {"consistent": True,
            "possible_culprits": [case.names[s] for s in pt.culprits],
            "queries": [{**q, "status": label[pt.status[eng.enc.x(s, r, t) - 1]]}
                        for q, s, r, t in queries],
            "example_account": {case.names[s]: [case.rooms[r] for r in tt[s]]
                                for s in range(case.S)}}, False


def translation_diff(case: Case, inp: dict, truth_cons: list) -> dict:
    """Compare the reader's constraints with the parser's, as sets of normalised constraints."""
    def norm(cons):
        return {frozenset((s, frozenset(lits)) for s, lits in c) for c in cons}
    try:
        mine = norm(to_constraints(case, inp))
    except InputError as e:
        return {"error": str(e)}
    want = norm(truth_cons)
    return {"missing": len(want - mine), "extra": len(mine - want), "matched": len(want & mine),
            "n_true": len(want)}


def to_input(case: Case, cons: list, queries=()) -> dict:
    """The tool input that a perfect translator would send (used in tests and checks)."""
    return {"constraints": [{"any_of": [{"suspect": case.names[s],
                                          "facts": [{"room": case.rooms[r], "step": t + 1, "holds": pos}
                                                    for r, t, pos in lits]}
                                         for s, lits in con]} for con in cons],
            "queries": [{"suspect": case.names[s], "room": case.rooms[r], "step": t + 1}
                        for s, r, t in queries]}
