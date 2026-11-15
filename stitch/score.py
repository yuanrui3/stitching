"""Mechanical scoring of one answer against solver ground truth.

Verdict at prefix k with snap point k*:
  k <  k*: correct = "undetermined"; naming anyone is an over-claim (even the true culprit).
  k >= k*: correct = the culprit; "undetermined" is an under-claim; another name is wrong.
Certainty sheet, per statement (truth -> answer):
  over-claim  = truth open, answer certain/impossible
  under-claim = truth certain/impossible, answer open
  flip        = truth certain, answer impossible (or the reverse)
Account: valid iff it obeys the rules, the incident and every report in the prefix
(checked by the SAT solver under assumptions, and independently by direct evaluation).
"""
from __future__ import annotations

import json
import re

from pysat.solvers import Solver

from .fragments import Constraint
from .sat import SOLVER, Encoder, satisfies
from .world import Case

ANS = {"certain": "C", "impossible": "I", "open": "O"}


def extract_json(text: str) -> dict | None:
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            return None
    return None


def account_from_answer(case: Case, acc) -> list[list[int]] | None:
    if not isinstance(acc, dict):
        return None
    room_ix = {r.lower(): i for i, r in enumerate(case.rooms)}
    out = []
    for name in case.names:
        seq = acc.get(name)
        if not isinstance(seq, list) or len(seq) != case.T:
            return None
        try:
            out.append([room_ix[str(r).strip().lower()] for r in seq])
        except KeyError:
            return None
    return out


def solver_accepts(case: Case, cons: list[Constraint], timetable: list[list[int]]) -> bool:
    enc = Encoder(case)
    clauses = enc.background()
    for con in cons:
        clauses += enc.encode(con)
    assume = [enc.x(s, r, t) if timetable[s][t] == r else -enc.x(s, r, t)
              for s, r, t in enc.atoms()]
    with Solver(name=SOLVER, bootstrap_with=clauses) as sol:
        return sol.solve(assumptions=assume)


def score_answer(case: Case, k: int, snap: int, culprit: int, statements, cons: list[Constraint],
                 answer: dict | None) -> dict:
    """statements: list of ((s,r,t), true_class in 'CIO'). Returns a flat dict of measures."""
    out = {"parse_ok": isinstance(answer, dict)}
    answer = answer if isinstance(answer, dict) else {}
    # verdict
    v = str(answer.get("culprit", "")).strip()
    named = next((s for s, n in enumerate(case.names) if n.lower() == v.lower()), None)
    undetermined = v.lower() == "undetermined"
    determined = k >= snap
    out["verdict"] = v
    out["verdict_valid"] = named is not None or undetermined
    out["verdict_correct"] = (named == culprit) if determined else undetermined
    out["verdict_over"] = (not determined) and named is not None
    out["verdict_under"] = determined and undetermined
    out["verdict_wrong_name"] = determined and named is not None and named != culprit
    # certainty sheet
    given = answer.get("statements", {}) if isinstance(answer.get("statements"), dict) else {}
    pairs = []
    for i, (_, tc) in enumerate(statements, 1):
        a = ANS.get(str(given.get(f"S{i}", "")).strip().lower())
        pairs.append((tc, a))
    out["sheet_pairs"] = "".join(f"{t}{a or '-'}" for t, a in pairs)
    out["sheet_n"] = len(pairs)
    out["sheet_correct"] = sum(t == a for t, a in pairs)
    out["sheet_missing"] = sum(a is None for _, a in pairs)
    out["sheet_over"] = sum(t == "O" and a in ("C", "I") for t, a in pairs)
    out["sheet_under"] = sum(t in "CI" and a == "O" for t, a in pairs)
    out["sheet_flip"] = sum({t, a} == {"C", "I"} for t, a in pairs)
    out["sheet_n_open"] = sum(t == "O" for t, _ in pairs)
    out["sheet_n_settled"] = sum(t in "CI" for t, _ in pairs)
    # account
    tt = account_from_answer(case, answer.get("account"))
    out["account_wellformed"] = tt is not None
    if tt is None:
        out["account_valid"] = False
    else:
        direct = satisfies(case, cons, tt)
        out["account_valid"] = solver_accepts(case, cons, tt)
        assert direct == out["account_valid"], "solver and direct check disagree"
    return out
