"""Render a case and its fragments as text, in two styles.

plain  - witness testimony in English; descriptions name visible features only.
formal - the same fragments as logic over atoms at(P, R, t), with each
         description already resolved to the suspects it fits.
The case header (rooms, doors, suspects, rules, incident) is identical in both
styles so that the rendering dial changes only the statements.
Steps are shown 1-based.
"""
from __future__ import annotations

from .fragments import Fragment, compile_fragment
from .world import Case, Desc

STYLES = ("plain", "formal")


def describe(desc: Desc) -> str:
    d = dict(desc)
    words = ["someone"]
    if "height" in d:
        words.append(d["height"])
    if "coat" in d:
        words.append(f"in a {d['coat']} coat")
    if "hat" in d:
        words.append("wearing a hat" if d["hat"] == "yes" else "without a hat")
    return " ".join(words)


def suspect_line(case: Case, s: int) -> str:
    a = case.attr(s)
    hat = "wears a hat" if a["hat"] == "yes" else "no hat"
    return f"- {case.names[s]}: {a['height']}, {a['coat']} coat, {hat}"


def render_header(case: Case) -> str:
    rooms = ", ".join(case.rooms)
    doors = "\n".join(f"- {case.rooms[a]} <-> {case.rooms[b]}" for a, b in case.edges())
    suspects = "\n".join(suspect_line(case, s) for s in range(case.S))
    ri, ti = case.incident
    return (
        f"THE HOUSE\n"
        f"Rooms: {rooms}.\n"
        f"Doors (each door joins two rooms and can be used both ways):\n{doors}\n\n"
        f"THE RULES\n"
        f"Time runs in steps 1 to {case.T}. At every step each suspect is in exactly one room. "
        f"Between one step and the next, a suspect either stays in the same room or walks "
        f"through one door into an adjacent room.\n\n"
        f"THE SUSPECTS (nobody else was in the house)\n{suspects}\n\n"
        f"THE INCIDENT\n"
        f"The incident happened in the {case.rooms[ri]} at step {ti + 1}. Exactly one suspect "
        f"was in the {case.rooms[ri]} at step {ti + 1}, and that suspect is the culprit."
    )


def _atom(case: Case, s: int, r: int, t: int) -> str:
    return f"at({case.names[s]}, {case.rooms[r]}, {t + 1})"


def _formal_constraint(case: Case, con) -> str:
    parts = []
    for s, lits in con:
        atoms = [("" if pos else "NOT ") + _atom(case, s, r, t) for r, t, pos in lits]
        parts.append(atoms[0] if len(atoms) == 1 else "(" + " AND ".join(atoms) + ")")
    return " OR ".join(parts)


def render_fragment(case: Case, f: Fragment, style: str) -> str:
    if style == "formal":
        cons = compile_fragment(case, f)
        return " AND ".join(_formal_constraint(case, c) for c in cons)
    room = case.rooms[f.room]
    if f.kind == "sighting":
        return f"At step {f.t + 1}, {describe(f.desc)} was in the {room}."
    if f.kind == "movement":
        return (f"Between steps {f.t + 1} and {f.t + 2}, {describe(f.desc)} walked from the "
                f"{room} to the {case.rooms[f.room2]}.")
    if f.kind == "absence":
        return f"Nobody was in the {room} at step {f.t + 1}."
    if f.kind == "alibi":
        return f"{case.names[f.who]} was in the {room} at step {f.t + 1}."
    raise ValueError(f.kind)


def render_reports(case: Case, frags: list[Fragment], style: str) -> str:
    if style == "plain":
        intro = ("WITNESS REPORTS\nEvery report is true. Faces were not seen, so most reports "
                 "describe a person only by height, coat colour and hat. A description such as "
                 "\"someone tall in a red coat\" means at least one suspect who has all the listed "
                 "features; features that are not mentioned could be anything.")
    else:
        intro = ("WITNESS REPORTS\nEvery report is true. Each report is written as a logical "
                 "statement. at(P, R, t) means suspect P is in room R at step t. "
                 "OR means at least one side holds, AND means both sides hold, NOT negates. "
                 "AND binds tighter than OR.")
    if not frags:
        return intro + "\n(No reports yet.)"
    lines = [f"{i}. {render_fragment(case, f, style)}" for i, f in enumerate(frags, 1)]
    return intro + "\n" + "\n".join(lines)


def render_statement(case: Case, atom: tuple[int, int, int], style: str) -> str:
    s, r, t = atom
    if style == "formal":
        return _atom(case, s, r, t)
    return f"{case.names[s]} was in the {case.rooms[r]} at step {t + 1}."


def render_case(case: Case, frags: list[Fragment], style: str) -> str:
    return render_header(case) + "\n\n" + render_reports(case, frags, style)
