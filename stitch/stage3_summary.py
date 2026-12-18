"""Stage 3 tables for scripts/summarize_run.py (measures fixed 2026-11-19, before any Stage 3 run).

`table(title, metrics, group_key, groups, label)` and `P(line)` are summarize_run's helpers;
`fmt` and `ratio_ci` come from stitch.stats.
"""
from __future__ import annotations

import pathlib
from collections import Counter

from .liar_labels import load_labels3
from .liars import N_WITNESSES
from .stage2_summary import HEADLINE
from .stats import INTERVALS_NOTE, intervals_table

ROUTES = ("none", "self-check", "pairwise", "higher-order")
ROUTE_NOTE = {"none": "no liars", "self-check": "each witness checked alone",
              "pairwise": "pairs of witnesses", "higher-order": "three or more witnesses"}


def liar_kind(rho) -> str:
    if rho is None:
        return "contradicts themself"
    return "ρ = 2 (only parsimony picks them)" if rho == 2 else "ρ ≥ 3"


def stage3_tables(rows, cfg, root: pathlib.Path, table, P, fmt, ratio_ci, dry_run=False):
    labels = load_labels3(root, cfg["split"], log=lambda *_: None)
    for r in rows:
        r["_W"] = labels[r["case_id"]]
        named = set(r.get("liars_named") or [])
        blame = r["_W"]["blame"]
        tot = sum(blame)
        wit = r["_W"]["witnesses"]
        r["_blame_share"] = (sum(b for w, b in zip(wit, blame) if w in named) / tot) if tot else None
        true = {wit[i] for i in r["_W"]["liars"]}
        r["_true_share"] = (sum(b for w, b in zip(wit, blame) if w in true) / tot) if tot else None

    LIARS = [
        ("liars exact", lambda r: r["liars_exact"], lambda r: 1),
        ("liars and culprit", lambda r: r["liars_exact"] and r["verdict_correct"], lambda r: 1),
        ("repair valid", lambda r: r.get("liars_repair_valid", False), lambda r: 1),
        ("too many", lambda r: r.get("liars_too_many", False), lambda r: 1),
        ("too few", lambda r: r.get("liars_too_few", False), lambda r: 1),
        ("right size, wrong members", lambda r: r["liars_wrong_members"], lambda r: 1),
    ]
    RATES = [
        ("false accusations per honest witness", lambda r: r.get("liars_false_accusations") or 0,
         lambda r: N_WITNESSES - r["liars_n_true"]),
        ("liars missed per liar", lambda r: r.get("liars_missed") or 0, lambda r: r["liars_n_true"]),
        ("blame captured", lambda r: r["_blame_share"] or 0, lambda r: r["_blame_share"] is not None),
        ("blame on the true liars (reference)", lambda r: r["_true_share"] or 0,
         lambda r: r["_true_share"] is not None),
    ]
    P("## Liars\n")
    P("Measures fixed on 2026-11-19, before any model saw a Stage 3 item (PLAN.md). \"Repair "
      "valid\": the witnesses not named tell a consistent story. \"Blame captured\": the share "
      "of the Shapley inconsistency blame (each minimal conflicting set of witnesses shares one "
      "unit equally) that falls on the named witnesses. Route: the shallowest check that finds "
      "exactly the true liars, from the case files alone (`stitch/liar_labels.py`).\n")
    counts = sorted({r["n_liars"] for r in rows})
    widths = sorted({r["width"] for r in rows})
    styles = sorted({r["style"] for r in rows})
    table("Liar set by number of liars", LIARS, lambda r: r["n_liars"], counts, lambda n: f"{n} liar" + ("" if n == 1 else "s"))
    table("Liar rates by number of liars", RATES, lambda r: r["n_liars"], counts, lambda n: f"{n} liar" + ("" if n == 1 else "s"))
    table("Liar set by the shallowest check that finds the liars", LIARS + RATES[:2],
          lambda r: r["_W"]["route"], ROUTES, lambda g: f"{g} ({ROUTE_NOTE[g]})")
    table("Liar set by erasure width", LIARS[:3] + RATES[:2], lambda r: r["width"], widths,
          lambda w: f"width {w}")
    table("Liar set by rendering", LIARS[:3] + RATES[:2], lambda r: r["style"], styles)

    # each true liar, by how they can be caught
    lrows = []
    for r in rows:
        W = r["_W"]
        named = set(r.get("liars_named") or [])
        for a in W["liars"]:
            lrows.append({"case_id": r["case_id"], "kind": liar_kind(W["rho"][str(a)]),
                          "caught": W["witnesses"][a] in named})
    if lrows:
        kinds = ["contradicts themself", "ρ = 2 (only parsimony picks them)", "ρ ≥ 3"]
        P("## Each liar, by how they can be caught\n")
        P("ρ = the fewest honest witnesses that must be set aside before the liar's reports fit "
          "(reports/math_notes.md, section 5).\n")
        P("| liar | caught |")
        P("|---|---|")
        for k in kinds:
            sub = [x for x in lrows if x["kind"] == k]
            if sub:
                P(f"| {k} | {fmt(ratio_ci(sub, lambda x: x['caught'], lambda x: 1))} |")
        P("")
    joint = [r for r in rows if r["n_liars"] == 2]
    if joint:
        table("Two-liar cases: identifiable only through the joint condition?", LIARS[:3],
              lambda r: r["_W"]["joint_only"], [False, True],
              lambda j: "joint condition only" if j else "each liar refuted f + 1 ways")

    # prediction 5, as fixed in PLAN.md
    wrong = [r for r in rows if r["liars_valid"] and not r["liars_exact"]]
    size = sum(not r["liars_size_right"] for r in wrong)
    members = sum(r["liars_wrong_members"] for r in wrong)
    P("## Prediction 5: wrong number of liars vs wrong liars\n")
    P(f"- answers with a valid but wrong liar set: {len(wrong)}; wrong size: {size} "
      f"(too many {sum(r['liars_too_many'] for r in wrong)}, too few "
      f"{sum(r['liars_too_few'] for r in wrong)}); right size, wrong members: {members}")
    verdict = ("cannot be judged (no wrong liar sets)" if not wrong
               else "holds" if size > members else "does not hold")
    P(f"- prediction 5 {verdict} (it holds if wrong size outnumbers right size with wrong members)"
      + (" — dry run, not a result" if dry_run else ""))
    P(f"- answers with no usable liar list: {sum(not r['liars_valid'] for r in rows)}; names "
      f"that are not witnesses: {sum(r.get('liars_unknown', 0) for r in rows)}\n")

    VERDICT = [("verdict correct", lambda r: r["verdict_correct"], lambda r: 1),
               ("under-claim", lambda r: r["verdict_under"], lambda r: 1),
               ("wrong name", lambda r: r["verdict_wrong_name"], lambda r: 1)]
    SHEET = [("sheet correct", lambda r: r["sheet_correct"], lambda r: r["sheet_n"]),
             ("over-claim (open→settled)", lambda r: r["sheet_over"], lambda r: r["sheet_n_open"]),
             ("under-claim (settled→open)", lambda r: r["sheet_under"], lambda r: r["sheet_n_settled"])]
    ACCOUNT = [("account valid", lambda r: r["account_valid"], lambda r: 1)]
    P("The verdict, sheet and account are judged against the honest witnesses' reports.\n")
    table("Verdict by number of liars", VERDICT, lambda r: r["n_liars"], counts, lambda n: f"{n} liar" + ("" if n == 1 else "s"))
    table("Certainty sheet by number of liars", SHEET, lambda r: r["n_liars"], counts, lambda n: f"{n} liar" + ("" if n == 1 else "s"))
    table("Account by number of liars", ACCOUNT, lambda r: r["n_liars"], counts, lambda n: f"{n} liar" + ("" if n == 1 else "s"))
    table("Everything by erasure width", VERDICT[:1] + SHEET[:1] + ACCOUNT, lambda r: r["width"], widths,
          lambda w: f"width {w}")
    # Gate 2 decision 9: Wilson and Beta-Binomial beside the bootstrap
    P("## Three intervals by number of liars\n")
    P(INTERVALS_NOTE)
    meas = [("liars exact", lambda r: int(bool(r["liars_exact"])), lambda r: 1, True),
            ("liars and culprit", lambda r: int(bool(r["liars_exact"] and r["verdict_correct"])),
             lambda r: 1, True)] + HEADLINE
    intervals_table(P, meas, [(f"{n} liar" + ("" if n == 1 else "s"), [r for r in rows if r["n_liars"] == n])
                              for n in counts] + [("all", rows)])
    route_counts = Counter(r["_W"]["route"] for r in rows)
    P(f"- items by route: {dict(sorted(route_counts.items()))}\n")
