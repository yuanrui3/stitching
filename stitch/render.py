"""Render a case and its fragments as text, in two styles.

plain  - witness testimony in English; descriptions name visible features only.
formal - the same fragments as logic over atoms at(P, R, t), with each
         description already resolved to the suspects it fits.
The case header (places, links, suspects, rules, incident) is identical in both
styles so that the rendering dial changes only the statements.
Steps are shown 1-based.

Two settings share this code. "house" (Stage 1: rooms and doors, "in the") is frozen:
its text must not change (prompt p1). "street" (Stage 2: places and paths, "at the")
adds hair and bag to the visible features, and writes an absence in formal style as
NOT at(anyone, R, t) instead of listing all 30 suspects.
"""
from __future__ import annotations

from .fragments import Fragment, compile_fragment
from .world import Case, Desc

STYLES = ("plain", "formal")

WORDS = {
    "house": {"title": "THE HOUSE", "places": "Rooms", "place": "room", "prep": "in",
              "links": "Doors (each door joins two rooms and can be used both ways):",
              "move": "walks through one door into an adjacent room",
              "stay": "stays in the same room", "be": "is in exactly one room",
              "who": "THE SUSPECTS (nobody else was in the house)"},
    "street": {"title": "THE STREET", "places": "Places", "place": "place", "prep": "at",
               "links": "Paths (each path joins two places and can be used both ways):",
               "move": "walks along one path to an adjacent place",
               "stay": "stays at the same place", "be": "is at exactly one place",
               "who": "THE SUSPECTS (nobody else was on the street)"},
}


def describe(desc: Desc) -> str:
    d = dict(desc)
    words = ["someone"]
    if "height" in d:
        words.append(d["height"])
    if "hair" in d:
        words.append(f"with {d['hair']} hair")
    if "coat" in d:
        words.append(f"in a {d['coat']} coat")
    if "hat" in d:
        words.append("wearing a hat" if d["hat"] == "yes" else "without a hat")
    if "bag" in d:
        words.append("carrying a bag" if d["bag"] == "yes" else "without a bag")
    return " ".join(words)


def suspect_line(case: Case, s: int) -> str:
    a = case.attr(s)
    hat = "wears a hat" if a["hat"] == "yes" else "no hat"
    line = f"- {case.names[s]}: {a['height']}, {a['coat']} coat, {hat}"
    if "hair" in a:
        line += f", {a['hair']} hair"
    if "bag" in a:
        line += ", carries a bag" if a["bag"] == "yes" else ", no bag"
    return line


def render_header(case: Case) -> str:
    w = WORDS[case.setting]
    rooms = ", ".join(case.rooms)
    doors = "\n".join(f"- {case.rooms[a]} <-> {case.rooms[b]}" for a, b in case.edges())
    suspects = "\n".join(suspect_line(case, s) for s in range(case.S))
    ri, ti = case.incident
    p, room = w["prep"], case.rooms[ri]
    return (
        f"{w['title']}\n"
        f"{w['places']}: {rooms}.\n"
        f"{w['links']}\n{doors}\n\n"
        f"THE RULES\n"
        f"Time runs in steps 1 to {case.T}. At every step each suspect {w['be']}. "
        f"Between one step and the next, a suspect either {w['stay']} or {w['move']}.\n\n"
        f"{w['who']}\n{suspects}\n\n"
        f"THE INCIDENT\n"
        f"The incident happened {p} the {room} at step {ti + 1}. Exactly one suspect "
        f"was {p} the {room} at step {ti + 1}, and that suspect is the culprit."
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
    p = WORDS[case.setting]["prep"]
    room = case.rooms[f.room]
    if style == "formal":
        if f.kind == "absence" and case.setting == "street":
            return f"NOT at(anyone, {room}, {f.t + 1})"
        cons = compile_fragment(case, f)
        return " AND ".join(_formal_constraint(case, c) for c in cons)
    if f.kind == "sighting":
        return f"At step {f.t + 1}, {describe(f.desc)} was {p} the {room}."
    if f.kind == "movement":
        return (f"Between steps {f.t + 1} and {f.t + 2}, {describe(f.desc)} walked from the "
                f"{room} to the {case.rooms[f.room2]}.")
    if f.kind == "absence":
        return f"Nobody was {p} the {room} at step {f.t + 1}."
    if f.kind == "alibi":
        return f"{case.names[f.who]} was {p} the {room} at step {f.t + 1}."
    raise ValueError(f.kind)


def render_reports(case: Case, frags: list[Fragment], style: str) -> str:
    if style == "plain":
        feats = ("height, coat colour and hat" if case.setting == "house"
                 else "height, hair, coat colour, hat and bag")
        intro = ("WITNESS REPORTS\nEvery report is true. Faces were not seen, so most reports "
                 f"describe a person only by {feats}. A description such as "
                 "\"someone tall in a red coat\" means at least one suspect who has all the listed "
                 "features; features that are not mentioned could be anything.")
    elif case.setting == "house":
        intro = ("WITNESS REPORTS\nEvery report is true. Each report is written as a logical "
                 "statement. at(P, R, t) means suspect P is in room R at step t. "
                 "OR means at least one side holds, AND means both sides hold, NOT negates. "
                 "AND binds tighter than OR.")
    else:
        intro = ("WITNESS REPORTS\nEvery report is true. Each report is written as a logical "
                 "statement. at(P, R, t) means suspect P is at place R at step t, and "
                 "at(anyone, R, t) means at least one suspect is at place R at step t. "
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
    return f"{case.names[s]} was {WORDS[case.setting]['prep']} the {case.rooms[r]} at step {t + 1}."


def render_case(case: Case, frags: list[Fragment], style: str) -> str:
    return render_header(case) + "\n\n" + render_reports(case, frags, style)
