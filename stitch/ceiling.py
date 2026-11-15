"""Translator ceiling: parse the prompt text, solve, answer. Must score 100%."""
from __future__ import annotations

from .parse import parse_prompt
from .sat import TruthEngine
from .tasks import LABELS


def ceiling_answer(prompt_text: str) -> dict:
    case, cons, atoms, _ = parse_prompt(prompt_text)
    eng = TruthEngine(case)
    eng.add_constraints(cons)
    pt = eng.truth()
    tt = eng.model_timetable()
    eng.close()
    enc = eng.enc
    culprit = case.names[pt.culprits[0]] if len(pt.culprits) == 1 else "undetermined"
    statements = {f"S{i}": LABELS[pt.status[enc.x(*a) - 1]] for i, a in enumerate(atoms, 1)}
    account = {case.names[s]: [case.rooms[r] for r in tt[s]] for s in range(case.S)}
    return {"culprit": culprit, "statements": statements, "account": account}
