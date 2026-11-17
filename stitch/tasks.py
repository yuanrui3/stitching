"""Questions put to a reader at one prefix, and the prompt text.

Three tasks per prompt: verdict, a 12-statement certainty sheet, one account.
Statements are atoms "P was in R at step t", sampled 4/4/4 across the solver's
true classes (certain / impossible / open). Atoms in the incident cell are left
out (the verdict covers them), and atoms that a report states verbatim (an alibi
or a width-1 sighting for certain; an absence for impossible) are used only when
a class runs short. When a class has fewer than 4 atoms in total, the shortfall
is filled from the largest remaining class and the actual mix is recorded.
"""
from __future__ import annotations

import random

from .fragments import Fragment, compile_all
from .render import render_case, render_statement
from .sat import Encoder, PrefixTruth
from .world import Case

LABELS = {"C": "certain", "I": "impossible", "O": "open"}
N_STATEMENTS = 12
PROMPT_VERSION = "p1"


def verbatim_atoms(case: Case, frags: list[Fragment]) -> tuple[set, set]:
    pos, neg = set(), set()
    for con in compile_all(case, frags):
        if len(con) == 1 and len(con[0][1]) == 1:
            s, ((r, t, p),) = con[0]
            (pos if p else neg).add((s, r, t))
    return pos, neg


def sample_statements(case: Case, frags: list[Fragment], truth: PrefixTruth,
                      rng: random.Random) -> list[tuple[tuple[int, int, int], str]]:
    enc = Encoder(case)
    ri, ti = case.incident
    pos, neg = verbatim_atoms(case, frags)
    classes: dict[str, tuple[list, list]] = {c: ([], []) for c in "CIO"}
    for a in enc.atoms():
        s, r, t = a
        if (r, t) == (ri, ti):
            continue
        st = truth.status[enc.x(s, r, t) - 1]
        trivial = (st == "C" and a in pos) or (st == "I" and a in neg)
        classes[st][1 if trivial else 0].append(a)
    pools = {}
    for c, (good, triv) in classes.items():
        rng.shuffle(good)
        rng.shuffle(triv)
        pools[c] = good + triv
    per = N_STATEMENTS // 3
    picked = []
    for c in "CIO":
        take = pools[c][:per]
        pools[c] = pools[c][per:]
        picked += [(a, c) for a in take]
    while len(picked) < N_STATEMENTS:
        c = max("CIO", key=lambda c: len(pools[c]))
        if not pools[c]:
            break
        picked.append((pools[c].pop(0), c))
    rng.shuffle(picked)
    return picked


TASK_TEXT = """YOUR TASK
Use only the rules and reports above. An "account" is a complete timetable (one room for every suspect at every step) that obeys the rules, the incident, and every report.

1. Culprit. If every possible account has the same culprit, name that suspect. Otherwise answer "undetermined".

2. Statements. For each statement below answer "certain" if it is true in every possible account, "impossible" if it is false in every possible account, or "open" if it is true in some possible accounts and false in others.
{statements}

3. One account. Give one complete timetable that is consistent with everything above: for each suspect, the room at each step from 1 to {T}.

Reply with only a JSON object in exactly this shape, with no other text:
{{"culprit": "<suspect name or undetermined>", "statements": {{"S1": "<certain|impossible|open>", ...}}, "account": {{"<suspect name>": ["<room at step 1>", ..., "<room at step {T}>"], ...}}}}"""


TASK_TEXT_STREET = (TASK_TEXT.replace("(one room for every suspect", "(one place for every suspect")
                    .replace("the room at each step", "the place at each step")
                    .replace("<room at step", "<place at step"))
assert TASK_TEXT_STREET.count("place") == 4


def build_prompt(case: Case, frags: list[Fragment], statements, style: str) -> str:
    lines = "\n".join(f"S{i}. {render_statement(case, a, style)}"
                      for i, (a, _) in enumerate(statements, 1))
    task = TASK_TEXT if case.setting == "house" else TASK_TEXT_STREET
    return render_case(case, frags, style) + "\n\n" + task.format(statements=lines, T=case.T)


SYSTEM_PROMPT = ("You are a careful analyst reconstructing events from partial witness reports. "
                 "Follow the output format exactly.")


def answer_schema(case: Case, n_statements: int) -> dict:
    """JSON schema for structured outputs (also used to validate replies)."""
    return {
        "type": "object",
        "properties": {
            "culprit": {"type": "string", "enum": list(case.names) + ["undetermined"]},
            "statements": {
                "type": "object",
                "properties": {f"S{i}": {"type": "string", "enum": ["certain", "impossible", "open"]}
                               for i in range(1, n_statements + 1)},
                "required": [f"S{i}" for i in range(1, n_statements + 1)],
                "additionalProperties": False,
            },
            "account": {
                "type": "object",
                "properties": {n: {"type": "array", "items": {"type": "string", "enum": list(case.rooms)}}
                               for n in case.names},
                "required": list(case.names),
                "additionalProperties": False,
            },
        },
        "required": ["culprit", "statements", "account"],
        "additionalProperties": False,
    }
