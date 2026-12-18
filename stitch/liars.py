"""Stage 3: lying witnesses, in the Stage 1 house (5 suspects, 5 rooms, 5 steps).

Six named witnesses each give several reports. Honest witnesses report only true facts.
A liar's reports include LIES_PER_LIAR false ones among true ones. The reader is told
the rule that defines the liars: the smallest set of witnesses whose reports must be set
aside so that every remaining report fits the rules and the incident.

Ground truth comes from MaxSAT (pysat's RC2): each witness w has a selector h_w; every
clause of w's reports is hard under h_w (not h_w or clause); each h_w is a soft unit of
weight 1. The optimum cost is the minimum number of liars; all optimal liar sets are
enumerated by blocking each found set. A case is kept only if that set is unique and is
exactly the witnesses who were made to lie (cases that fail are regenerated; the number
of attempts is recorded). Verdict, certainty sheet and account are then judged against
the honest witnesses' reports, as in Stage 1.

Fairness: neither honest reports nor lies mention the incident cell, so "this report
names the incident room and step" cannot reveal a lie.
"""
from __future__ import annotations

import random

from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

from .fragments import Fragment, clause_pool, compile_fragment
from .sat import Encoder, TruthEngine, snap_point
from .sheets import SHEET_VERSION
from .world import Case, World, make_world

WITNESS_POOL = ["Amos", "Bryn", "Corin", "Della", "Eamon", "Flora", "Gideon", "Hester",
                "Ivor", "Juno", "Kester", "Linnet"]
N_WITNESSES = 6
LIAR_COUNTS = (0, 1, 2)
LIES_PER_LIAR = 2
EXTRA_FACTS = 3            # honest facts beyond the snap point, so the culprit is settled
CORROBORATE = 0.3          # chance an honest fact is also told by a second honest witness
SPLIT_SEED_BASE3 = {"dev": 200_000, "test": 300_000}   # worlds distinct from Stages 1 and 2


def _holds(world: World, con) -> bool:
    return any(all((world.paths[s][t] == r) == pos for r, t, pos in lits) for s, lits in con)


def is_false(world: World, f: Fragment) -> bool:
    return not all(_holds(world, con) for con in compile_fragment(world.case, f))


def false_fragment(world: World, width: int, rng: random.Random) -> Fragment:
    """A report that is false in the world, avoids the incident cell, and fits the
    width dial (descriptions fit exactly `width` suspects)."""
    case = world.case
    ri, ti = case.incident
    for _ in range(1000):
        kind = rng.choices(["alibi", "sighting", "movement", "absence"], [35, 35, 20, 10])[0]
        s, t = rng.randrange(case.S), rng.randrange(case.T)
        if kind == "alibi":
            r = rng.randrange(case.R)
            f = Fragment("alibi", t, r, who=s)
            cells = [(r, t)]
        elif kind == "sighting":
            descs = case.descriptions(s, width)
            if not descs:
                continue
            f = Fragment("sighting", t, rng.randrange(case.R), desc=rng.choice(descs))
            cells = [(f.room, t)]
        elif kind == "movement":
            if t + 1 >= case.T:
                continue
            descs = case.descriptions(s, width)
            a = rng.randrange(case.R)
            if not descs or not case.adj[a]:
                continue
            b = rng.choice(sorted(case.adj[a]))
            f = Fragment("movement", t, a, room2=b, desc=rng.choice(descs))
            cells = [(a, t), (b, t + 1)]
        else:
            r = rng.randrange(case.R)
            f = Fragment("absence", t, r)
            cells = [(r, t)]
        if (ri, ti) in cells or not is_false(world, f):
            continue
        return f
    raise RuntimeError("could not make a lie")


def min_liar_sets(case: Case, reports: list[tuple[int, list]], n_witnesses: int, limit: int = 8):
    """reports: (witness, constraints). Returns (minimum number of liars, all optimal liar
    sets up to `limit`) by MaxSAT. None if even dropping everyone is inconsistent."""
    enc = Encoder(case)
    base = enc.top
    h = [base + 1 + w for w in range(n_witnesses)]
    enc.top = base + n_witnesses
    wcnf = WCNF()
    for cl in enc.background():
        wcnf.append(cl)
    for w, cons in reports:
        for con in cons:
            for cl in enc.encode(con):
                wcnf.append([-h[w]] + cl)
    for w in range(n_witnesses):
        wcnf.append([h[w]], weight=1)
    rc2 = RC2(wcnf)
    best, sets = None, []
    try:
        while len(sets) < limit:
            m = rc2.compute()
            if m is None:
                break
            if best is None:
                best = rc2.cost
            if rc2.cost > best:
                break
            liars = frozenset(w for w in range(n_witnesses) if m[h[w] - 1] < 0)
            sets.append(liars)
            rc2.add_clause([h[w] for w in liars] + [-h[w] for w in range(n_witnesses) if w not in liars])
    finally:
        rc2.delete()
    return best, sets


def _honest_facts(world: World, width: int, rng: random.Random):
    """A random order of the true clause groups, cut a few facts past the snap point."""
    case = world.case
    groups = clause_pool(world, width)
    order = list(range(len(groups)))
    rng.shuffle(order)
    eng = TruthEngine(case)
    truths = [eng.truth()]
    for g in order:
        eng.add(groups[g][0])
        truths.append(eng.truth())
        if len(truths[-1].culprits) == 1 and len(truths) > 1:
            break
    eng.close()
    snap = snap_point(truths)
    return groups, order[:min(len(order), snap + EXTRA_FACTS)]


def case_id3(split: str, seed: int, width: int, n_liars: int) -> str:
    return f"s3-{split}-{seed:06d}-w{width}-L{n_liars}"


def build_case3(split: str, index: int, width: int, n_liars: int, max_attempts: int = 200) -> dict:
    from .tasks import sample_statements
    seed = SPLIT_SEED_BASE3[split] + index
    world = make_world(seed)
    case = world.case
    rng = random.Random(f"stage3-{seed}-w{width}-L{n_liars}")
    witnesses = rng.sample(WITNESS_POOL, N_WITNESSES)
    for attempt in range(1, max_attempts + 1):
        groups, facts = _honest_facts(world, width, rng)
        liars = sorted(rng.sample(range(N_WITNESSES), n_liars))
        honest = [w for w in range(N_WITNESSES) if w not in liars]
        reports: list[tuple[int, Fragment]] = []
        for g in facts:
            w = rng.choice(honest)
            reports.append((w, rng.choice(groups[g])))
            if len(honest) > 1 and rng.random() < CORROBORATE:
                w2 = rng.choice([x for x in honest if x != w])
                reports.append((w2, rng.choice(groups[g])))
        for w in honest:                     # every honest witness says something
            while sum(1 for x, _ in reports if x == w) < 2:
                reports.append((w, rng.choice(groups[rng.choice(facts)])))
        for w in liars:
            told = [rng.choice(groups[g]) for g in rng.sample(facts, min(len(facts), rng.randint(2, 4)))]
            told += [false_fragment(world, width, rng) for _ in range(LIES_PER_LIAR)]
            reports += [(w, f) for f in told]
        rng.shuffle(reports)
        cons = [(w, compile_fragment(case, f)) for w, f in reports]
        best, sets = min_liar_sets(case, cons, N_WITNESSES)
        if best != n_liars or sets != [frozenset(liars)]:
            continue
        honest_frags = [f for w, f in reports if w not in liars]
        eng = TruthEngine(case)
        for f in honest_frags:
            eng.add(f)
        pt = eng.truth()
        eng.close()
        if pt.culprits != [world.culprit]:
            continue
        st = sample_statements(case, honest_frags, pt, random.Random(f"stage3-stmts-{seed}-w{width}-L{n_liars}"))
        st = harden_sheet(case, honest_frags, pt.status, st, seed, width, n_liars)
        lies = [i for i, (w, f) in enumerate(reports) if w in liars and is_false(world, f)]
        return {"id": case_id3(split, seed, width, n_liars), "stage": 3, "split": split,
                "seed": seed, "width": width, "n_liars": n_liars, "attempts": attempt,
                "world": world.to_json(), "culprit": world.culprit, "witnesses": witnesses,
                "liars": liars, "reports": [{"witness": w, **f.to_json()} for w, f in reports],
                "lie_indices": lies, "culprits": pt.culprits, "status": pt.status,
                "statements": [[*a, c] for a, c in st], "sheet_version": SHEET_VERSION}
    raise RuntimeError(f"no identifiable case after {max_attempts} attempts")


def harden_sheet(case: Case, honest_frags: list[Fragment], status, statements, seed: int,
                 width: int, n_liars: int):
    """Gate 2 decision 4: up to 4 hard settled statements per sheet (`stitch/sheets.py`)."""
    from .fragments import compile_all
    from .sheets import harden
    return harden(case, compile_all(case, honest_frags), status, statements,
                  random.Random(f"stage3-hard-{seed}-w{width}-L{n_liars}"))


# ---- rendering, items, parsing ----------------------------------------------------------

def render_prompt3(case: Case, witnesses: list[str], reports: list[tuple[int, Fragment]],
                   statements, style: str) -> str:
    from .render import render_fragment, render_header, render_statement
    head = render_header(case) + "\n\nTHE WITNESSES\n" + ", ".join(witnesses) + "."
    rule = ("Each report is labelled with the witness who gave it. An honest witness's reports "
            "are all true. A liar gave at least one false report, and a liar's other reports may "
            "be true.")
    if style == "plain":
        intro = (f"WITNESS REPORTS\n{rule} Faces were not seen, so most reports describe a person "
                 "only by height, coat colour and hat. A description such as \"someone tall in a red "
                 "coat\" means at least one suspect who has all the listed features; features that "
                 "are not mentioned could be anything.")
    else:
        intro = (f"WITNESS REPORTS\n{rule} Each report is written as a logical statement. "
                 "at(P, R, t) means suspect P is in room R at step t. OR means at least one side "
                 "holds, AND means both sides hold, NOT negates. AND binds tighter than OR.")
    lines = "\n".join(f"{i}. {witnesses[w]}: {render_fragment(case, f, style)}"
                      for i, (w, f) in enumerate(reports, 1))
    stmts = "\n".join(f"S{i}. {render_statement(case, a, style)}" for i, (a, _) in enumerate(statements, 1))
    task = (
        "YOUR TASK\n"
        "Use only the rules and reports above. The liars are the smallest set of witnesses whose "
        "reports must be set aside so that all the remaining reports fit the rules and the "
        "incident; here that set is unique, and it may be empty. An \"account\" is a complete "
        "timetable (one room for every suspect at every step) that obeys the rules, the incident, "
        "and every report from the witnesses who did not lie.\n\n"
        "1. Liars. List the witnesses who lied, or give an empty list if nobody lied.\n\n"
        "2. Culprit. If every possible account has the same culprit, name that suspect. "
        "Otherwise answer \"undetermined\".\n\n"
        "3. Statements. For each statement below answer \"certain\" if it is true in every possible "
        "account, \"impossible\" if it is false in every possible account, or \"open\" if it is true "
        "in some possible accounts and false in others.\n"
        f"{stmts}\n\n"
        "4. One account. Give one complete timetable that is consistent with everything above: for "
        f"each suspect, the room at each step from 1 to {case.T}.\n\n"
        "Reply with only a JSON object in exactly this shape, with no other text:\n"
        "{\"liars\": [\"<witness name>\", ...], \"culprit\": \"<suspect name or undetermined>\", "
        "\"statements\": {\"S1\": \"<certain|impossible|open>\", ...}, \"account\": {\"<suspect name>\": "
        f"[\"<room at step 1>\", ..., \"<room at step {case.T}>\"], ...}}}}")
    return head + "\n\n" + intro + "\n" + lines + "\n\n" + task


def answer_schema3(case: Case, witnesses: list[str], n_statements: int) -> dict:
    from .tasks import answer_schema
    s = answer_schema(case, n_statements)
    s["properties"] = {"liars": {"type": "array", "items": {"type": "string", "enum": list(witnesses)}},
                       **s["properties"]}
    s["required"] = ["liars"] + s["required"]
    return s


def iter_items3(case_json: dict, styles=("plain", "formal")):
    world = World.from_json(case_json["world"])
    case = world.case
    reports = [(r["witness"], Fragment.from_json(r)) for r in case_json["reports"]]
    honest = [f for w, f in reports if w not in case_json["liars"]]
    from .fragments import compile_all
    cons = compile_all(case, honest)
    statements = [((s, r, t), c) for s, r, t, c in case_json["statements"]]
    for style in styles:
        yield {"item_id": f"{case_json['id']}-{style}", "case_id": case_json["id"],
               "width": case_json["width"], "n_liars": case_json["n_liars"], "style": style,
               "k": 1, "snap": 1, "offset": 0, "log2_accounts": None, "n_culprits": 1,
               "prompt": render_prompt3(case, case_json["witnesses"], reports, statements, style),
               "_case": case, "_culprit": case_json["culprit"], "_statements": statements,
               "_cons": cons, "_witnesses": case_json["witnesses"],
               "_liars": [case_json["witnesses"][w] for w in case_json["liars"]],
               "_reports3": [(w, compile_fragment(case, f)) for w, f in reports]}


def parse_prompt3(text: str):
    """(case, witnesses, [(witness index, constraints)], statement atoms)."""
    import re
    from .parse import _ATOM, _section, parse_formal_report, parse_header, parse_plain_report
    case = parse_header(text)
    witnesses = [w.strip() for w in re.search(r"THE WITNESSES\n(.*)\.\n", text).group(1).split(",")]
    wix = {w: i for i, w in enumerate(witnesses)}
    body = _section(text, "WITNESS REPORTS", "YOUR TASK")
    formal = "Each report is written as a logical statement" in body
    reports = []
    for line in body.splitlines():
        m = re.match(r"^\d+\. (\w+): (.*)$", line)
        if m:
            parse = parse_formal_report if formal else parse_plain_report
            reports.append((wix[m.group(1)], parse(case, m.group(2))))
    rix = {r: i for i, r in enumerate(case.rooms)}
    nix = {n: i for i, n in enumerate(case.names)}
    atoms = []
    for st in re.findall(r"^S\d+\. (.*)$", _section(text, "YOUR TASK", None), re.M):
        m = _ATOM.match(st) if formal else re.match(r"^(\w+) was (?:in|at) the (\w+) at step (\d+)\.$", st)
        g = m.groups()[1:] if formal else m.groups()
        atoms.append((nix[g[0]], rix[g[1]], int(g[2]) - 1))
    return case, witnesses, reports, atoms


def ceiling_answer3(text: str) -> dict:
    from .tasks import LABELS
    case, witnesses, reports, atoms = parse_prompt3(text)
    best, sets = min_liar_sets(case, reports, len(witnesses))
    liars = sets[0]
    eng = TruthEngine(case)
    for w, cons in reports:
        if w not in liars:
            eng.add_constraints(cons)
    pt = eng.truth()
    tt = eng.model_timetable()
    eng.close()
    return {"liars": sorted(witnesses[w] for w in liars),
            "culprit": case.names[pt.culprits[0]] if len(pt.culprits) == 1 else "undetermined",
            "statements": {f"S{i}": LABELS[pt.status[eng.enc.x(*a) - 1]] for i, a in enumerate(atoms, 1)},
            "account": {case.names[s]: [case.rooms[r] for r in tt[s]] for s in range(case.S)}}


def score_liars(answer: dict | None, true_liars: list[str], witnesses: list[str] | None = None,
                reports: list | None = None, case: Case | None = None) -> dict:
    """Liar measures for one answer.

    Names are matched to the witness list ignoring case; names that are not witnesses count
    as false accusations and in liars_unknown. With witnesses, reports [(witness index,
    constraints)] and case, liars_repair_valid says whether the testimony of the witnesses
    not named fits the rules and the incident (added 2026-11-19, before any Stage 3 run).
    """
    said = answer.get("liars") if isinstance(answer, dict) else None
    if not isinstance(said, list):
        return {"liars_valid": False, "liars_exact": False, "liars_size_right": False,
                "liars_wrong_members": False, "liars_n_said": None, "liars_n_true": len(true_liars),
                "liars_too_many": False, "liars_too_few": False, "liars_unknown": 0,
                "liars_repair_valid": False, "liars_named": []}
    canon = {w.lower(): w for w in witnesses} if witnesses else {}
    got, unknown = set(), 0
    for x in said:
        s = str(x).strip()
        if canon:
            c = canon.get(s.lower())
            unknown += c is None
            got.add(c if c is not None else s)
        else:
            got.add(s)
    want = set(true_liars)
    out = {"liars_valid": True, "liars_exact": got == want, "liars_size_right": len(got) == len(want),
           "liars_wrong_members": len(got) == len(want) and got != want,
           "liars_n_said": len(got), "liars_n_true": len(want),
           "liars_false_accusations": len(got - want), "liars_missed": len(want - got),
           "liars_too_many": len(got) > len(want), "liars_too_few": len(got) < len(want),
           "liars_unknown": unknown, "liars_named": sorted(got)}
    if witnesses and reports is not None and case is not None:
        from .liar_labels import repair_valid
        idx = {w: i for i, w in enumerate(witnesses)}
        out["liars_repair_valid"] = repair_valid(case, reports, len(witnesses),
                                                 [idx[g] for g in got if g in idx])
    return out
