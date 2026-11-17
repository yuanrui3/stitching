"""Parser for rendered prompts: text -> (case, constraints, statements).

Used by the translator ceiling. Deliberately independent of the generator: it
does not import render.py or fragments.compile_fragment, and it resolves
descriptions to suspects from the parsed attribute table itself. If the ceiling
does not score 100%, either the rendering is ambiguous or the generator's
ground truth is wrong.
"""
from __future__ import annotations

import re

from .world import ATTR_KEYS, Case


class ParseError(ValueError):
    pass


def _section(text: str, start: str, end: str | None) -> str:
    i = text.index(start) + len(start)
    j = text.index(end, i) if end else len(text)
    return text[i:j]


def parse_header(text: str) -> Case:
    rooms = [r.strip() for r in re.search(r"^(?:Rooms|Places): (.*)\.$", text, re.M).group(1).split(",")]
    rix = {r: i for i, r in enumerate(rooms)}
    adj = [set() for _ in rooms]
    for a, b in re.findall(r"^- (\w+) <-> (\w+)$", text, re.M):
        adj[rix[a]].add(rix[b])
        adj[rix[b]].add(rix[a])
    T = int(re.search(r"Time runs in steps 1 to (\d+)\.", text).group(1))
    names, attrs = [], []
    for name, h, c, hat, hair, bag in re.findall(
            r"^- (\w+): (tall|short), (\w+) coat, (wears a hat|no hat)"
            r"(?:, (\w+) hair)?(?:, (carries a bag|no bag))?$", text, re.M):
        names.append(name)
        a = [("height", h), ("coat", c), ("hat", "yes" if hat == "wears a hat" else "no")]
        if hair:
            a.append(("hair", hair))
        if bag:
            a.append(("bag", "yes" if bag == "carries a bag" else "no"))
        attrs.append(tuple(a))
    m = re.search(r"The incident happened (?:in|at) the (\w+) at step (\d+)\.", text)
    incident = (rix[m.group(1)], int(m.group(2)) - 1)
    setting = "street" if text.startswith("THE STREET") else "house"
    return Case(tuple(names), tuple(attrs), tuple(rooms), tuple(frozenset(a) for a in adj),
                frozenset(), T, incident, setting)


_DESC = re.compile(r"^someone(?: (tall|short))?(?: with (\w+) hair)?(?: in a (\w+) coat)?"
                   r"(?: (wearing a hat|without a hat))?(?: (carrying a bag|without a bag))?$")


def _fits(case: Case, desc_text: str) -> list[int]:
    m = _DESC.match(desc_text)
    if not m or not any(m.groups()):
        raise ParseError(f"bad description: {desc_text!r}")
    want = {}
    if m.group(1):
        want["height"] = m.group(1)
    if m.group(2):
        want["hair"] = m.group(2)
    if m.group(3):
        want["coat"] = m.group(3)
    if m.group(4):
        want["hat"] = "yes" if m.group(4) == "wearing a hat" else "no"
    if m.group(5):
        want["bag"] = "yes" if m.group(5) == "carrying a bag" else "no"
    out = []
    for s in range(case.S):
        a = dict(case.attrs[s])
        if all(a[k] == v for k, v in want.items()):
            out.append(s)
    return out


def parse_plain_report(case: Case, line: str):
    rix = {r: i for i, r in enumerate(case.rooms)}
    nix = {n: i for i, n in enumerate(case.names)}
    m = re.match(r"^At step (\d+), (someone.*?) was (?:in|at) the (\w+)\.$", line)
    if m:
        t, r = int(m.group(1)) - 1, rix[m.group(3)]
        return [tuple((s, ((r, t, True),)) for s in _fits(case, m.group(2)))]
    m = re.match(r"^Between steps (\d+) and (\d+), (someone.*?) walked from the (\w+) to the (\w+)\.$", line)
    if m:
        t = int(m.group(1)) - 1
        if int(m.group(2)) != t + 2:
            raise ParseError(line)
        r1, r2 = rix[m.group(4)], rix[m.group(5)]
        return [tuple((s, ((r1, t, True), (r2, t + 1, True))) for s in _fits(case, m.group(3)))]
    m = re.match(r"^Nobody was (?:in|at) the (\w+) at step (\d+)\.$", line)
    if m:
        r, t = rix[m.group(1)], int(m.group(2)) - 1
        return [((s, ((r, t, False),)),) for s in range(case.S)]
    m = re.match(r"^(\w+) was (?:in|at) the (\w+) at step (\d+)\.$", line)
    if m:
        return [((nix[m.group(1)], ((rix[m.group(2)], int(m.group(3)) - 1, True),)),)]
    raise ParseError(f"unparsed report: {line!r}")


_ATOM = re.compile(r"^(NOT )?at\((\w+), (\w+), (\d+)\)$")


def parse_formal_report(case: Case, line: str):
    rix = {r: i for i, r in enumerate(case.rooms)}
    nix = {n: i for i, n in enumerate(case.names)}

    m = re.match(r"^NOT at\(anyone, (\w+), (\d+)\)$", line.strip())
    if m:
        r, t = rix[m.group(1)], int(m.group(2)) - 1
        return [((s, ((r, t, False),)),) for s in range(case.S)]

    def lit(tok):
        m = _ATOM.match(tok.strip())
        if not m:
            raise ParseError(f"bad atom {tok!r}")
        return nix[m.group(2)], (rix[m.group(3)], int(m.group(4)) - 1, m.group(1) is None)

    disjuncts = []
    for part in line.split(" OR "):
        part = part.strip()
        if part.startswith("(") and part.endswith(")"):
            part = part[1:-1]
        disjuncts.append([lit(tok) for tok in part.split(" AND ")])
    if len(disjuncts) == 1:
        d = disjuncts[0]
        if len({s for s, _ in d}) == 1:  # one suspect: a single conjunction
            return [((d[0][0], tuple(l for _, l in d)),)]
        return [((s, (l,)),) for s, l in d]  # across suspects: one unit constraint each
    cons = []
    for d in disjuncts:
        who = {s for s, _ in d}
        if len(who) != 1:
            raise ParseError(f"disjunct mixes suspects: {line!r}")
        cons.append((d[0][0], tuple(l for _, l in d)))
    return [tuple(cons)]


def parse_prompt(text: str):
    """Returns (case, constraints, statement_atoms, style)."""
    case = parse_header(text)
    reports = _section(text, "WITNESS REPORTS", "YOUR TASK")
    style = "formal" if "Each report is written as a logical statement" in reports else "plain"
    cons = []
    for line in reports.splitlines():
        m = re.match(r"^\d+\. (.*)$", line)
        if not m:
            continue
        body = m.group(1)
        cons += (parse_formal_report if style == "formal" else parse_plain_report)(case, body)
    rix = {r: i for i, r in enumerate(case.rooms)}
    nix = {n: i for i, n in enumerate(case.names)}
    atoms = []
    for body in re.findall(r"^S\d+\. (.*)$", _section(text, "YOUR TASK", None), re.M):
        if style == "formal":
            m = _ATOM.match(body)
            atoms.append((nix[m.group(2)], rix[m.group(3)], int(m.group(4)) - 1))
        else:
            m = re.match(r"^(\w+) was (?:in|at) the (\w+) at step (\d+)\.$", body)
            atoms.append((nix[m.group(1)], rix[m.group(2)], int(m.group(3)) - 1))
    return case, cons, atoms, style
