"""Stage 2 tables for scripts/summarize_run.py (fixed 2026-11-25, before any Stage 2 run).

Prediction 3 (PLAN.md), scored per run, for the part that belongs to the run's arm:
  arm alone:  "degrades" holds if verdict accuracy at 100 reports minus at 3,000 has a paired
              (world-resampled) 95% CI above 0
  arm solver: "flat" holds if the with-solver verdict accuracy ranges within 10 points across
              the four sizes (point estimates); "translation errors" holds if at least 80% of
              items with any error have a fullest translation that is not exact
"Accuracy" means verdict accuracy, the headline measure; sheet accuracy is shown beside it.
The full prediction combines both arms of a model and is judged in the Stage 2 report.
"""
from __future__ import annotations

from collections import defaultdict

from .stats import INTERVALS_NOTE, cluster_boot, intervals_table

SIZES = (100, 300, 1000, 3000)
HEADLINE = [("verdict correct", lambda r: int(bool(r["verdict_correct"])), lambda r: 1, True),
            ("all 12 sheet answers right", lambda r: int(r["sheet_correct"] == r["sheet_n"]), lambda r: 1, True),
            ("account valid", lambda r: int(bool(r["account_valid"])), lambda r: 1, True),
            ("sheet statements right", lambda r: r["sheet_correct"], lambda r: r["sheet_n"], False)]


def _acc(rows, f):
    return sum(bool(f(r)) for r in rows) / len(rows) if rows else None


def stage2_tables(rows, cfg, table, P, fmt, ratio_ci, dry_run=False):
    sizes = [s for s in SIZES if any(r.get("size") == s for r in rows)]
    widths = sorted({r["width"] for r in rows})
    pre = lambda r: r["offset"] < 0  # noqa: E731
    post = lambda r: r["offset"] >= 0  # noqa: E731
    P("## Stage 2 by size\n")
    P("Each world is asked at every size (100, 300, 1,000, 3,000 reports), at N − 1 (not yet "
      "settled) and N (settled by report N). The settling report is always the last one, so the "
      "N − 1 / N contrast also tests the end of the context (reports/math_notes.md, section 6).\n")
    SIZE_M = [("verdict correct", lambda r: r["verdict_correct"], lambda r: 1),
              ("over-claim at N − 1", lambda r: r["verdict_over"], pre),
              ("under-claim at N", lambda r: r["verdict_under"], post),
              ("wrong name at N", lambda r: r["verdict_wrong_name"], post),
              ("sheet correct", lambda r: r["sheet_correct"], lambda r: r["sheet_n"]),
              ("account valid", lambda r: r["account_valid"], lambda r: 1)]
    table("Everything by size", SIZE_M, lambda r: r.get("size"), sizes, lambda s: f"{s:,} reports")
    table("Verdict by size and width", SIZE_M[:1], lambda r: (r.get("size"), r["width"]),
          [(s, w) for s in sizes for w in widths], lambda g: f"{g[0]:,} reports, width {g[1]}")
    table("Verdict by size and rendering", SIZE_M[:1], lambda r: (r.get("size"), r["style"]),
          [(s, st) for s in sizes for st in ("plain", "formal")], lambda g: f"{g[0]:,} reports, {g[1]}")

    # matched pairs: N - 1 and N of one case, size and rendering
    by = defaultdict(dict)
    for r in rows:
        by[(r["case_id"], r.get("size"), r["style"])][r["offset"]] = r
    pairs = [{"case_id": k[0], "size": k[1], "both": p[-1]["verdict_correct"] and p[0]["verdict_correct"]}
             for k, p in by.items() if -1 in p and 0 in p]
    halves = [{"size": k[1], "has": "N − 1" if -1 in p else "N"} for k, p in by.items()
              if (-1 in p) != (0 in p)]
    P("## Matched pairs: N − 1 and N both right\n")
    P("Each size asks one case only twice, just before the settling report and at it, so this "
      "measures whether the verdict changes correctly, not whether a right answer persists. "
      "Pairs with one side missing are counted, not scored.\n")
    P("| group | both right | complete pairs | one side missing |")
    P("|---|---|---|---|")
    for s in sizes:
        sub = [m for m in pairs if m["size"] == s]
        half = [h for h in halves if h["size"] == s]
        if sub or half:
            k = sum(bool(m["both"]) for m in sub)
            cell = fmt(ratio_ci(sub, lambda m: m['both'], lambda m: 1)) if sub else "–"
            miss = ", ".join(f"{sum(h['has'] == x for h in half)} with only {x}"
                             for x in ("N − 1", "N") if any(h["has"] == x for h in half)) or "0"
            P(f"| {s:,} reports | {cell} ({k} of {len(sub)}) | {len(sub)} | {miss} |")
    P("")

    # width 1: sizes 1,000 and 3,000 hold the same distinct facts (3,000 adds repeats)
    w1 = [r for r in rows if r["width"] == 1 and r.get("size") in (1000, 3000)]
    if {r.get("size") for r in w1} == {1000, 3000}:
        def gap(f):
            def stat(rs):
                a, b = ([x for x in rs if x.get("size") == s] for s in (3000, 1000))
                return None if not a or not b else _acc(a, f) - _acc(b, f)
            return stat
        v = cluster_boot(w1, gap(lambda r: r["verdict_correct"]))
        s = cluster_boot(w1, gap(lambda r: r["sheet_correct"] == r["sheet_n"]))
        P("## Width 1: length alone (3,000 − 1,000 reports)\n")
        P("At width 1 a world has only about 970 distinct true facts, so the 1,000- and 3,000-report "
          "haystacks hold the same facts and differ mainly by repetition. Paired by world.\n")
        P(f"- verdict correct: {_pp(v)}; all 12 sheet answers right: {_pp(s)}\n")

    # Gate 2 decision 9: Wilson and Beta-Binomial beside the bootstrap (10 worlds per size)
    P("## Three intervals by size\n")
    P(INTERVALS_NOTE)
    intervals_table(P, HEADLINE, [(f"{s:,} reports", [r for r in rows if r.get("size") == s])
                                  for s in sizes] + [("all", rows)])

    # prediction 3, the part this run can score
    P("## Prediction 3 (this run's part)\n")
    arm = cfg.get("arm", "alone")
    note = " — dry run, not a result" if dry_run else ""
    if 100 in sizes and 3000 in sizes and arm == "alone":
        def drop(rs):
            a = [x for x in rs if x.get("size") == 100]
            b = [x for x in rs if x.get("size") == 3000]
            return None if not a or not b else _acc(a, lambda r: r["verdict_correct"]) - _acc(b, lambda r: r["verdict_correct"])
        t = cluster_boot(rows, drop)
        holds = t[1] is not None and t[1] > 0
        P(f"- alone, \"degrades\": verdict accuracy at 100 minus at 3,000 = {_pp(t)}; "
          f"{'holds' if holds else 'does not hold'} (needs the CI above 0){note}")
    if arm == "solver":
        accs = {s: _acc([r for r in rows if r.get("size") == s], lambda r: r["verdict_correct"]) for s in sizes}
        spread = max(accs.values()) - min(accs.values()) if accs else None
        if len(sizes) == len(SIZES):
            P(f"- with solver, \"flat\": verdict accuracy by size "
              + ", ".join(f"{s:,}: {100 * a:.1f}%" for s, a in accs.items())
              + f"; range {100 * spread:.1f} points; {'holds' if spread <= 0.10 else 'does not hold'} "
              f"(needs ≤ 10){note}")
        else:
            P(f"- with solver, \"flat\": not judged, sizes run were {sizes} (needs all four)")
        wrong = [r for r in rows if not (r["verdict_correct"] and r["sheet_correct"] == r["sheet_n"]
                                         and r["account_valid"])]
        inexact = sum(not r.get("translation_exact") for r in wrong)
        no_call = sum(not r.get("n_tool_calls") for r in wrong)
        if wrong:
            share = inexact / len(wrong)
            P(f"- with solver, \"translation errors\": {inexact} of {len(wrong)} items with any error "
              f"({100 * share:.0f}%) have a fullest translation that is not exact ({no_call} made no "
              f"tool call); {'holds' if share >= 0.8 else 'does not hold'} (needs ≥ 80%){note}")
        else:
            P("- with solver, \"translation errors\": cannot be judged (no items with an error)")
    if arm == "alone" and not (100 in sizes and 3000 in sizes):
        P(f"- alone, \"degrades\": not judged, sizes run were {sizes} (needs 100 and 3,000)")
    P("")


def _pp(t):
    m, lo, hi = t
    if m is None:
        return "–"
    if lo is None:
        return f"{100 * m:+.1f} points"
    return f"{100 * m:+.1f} points [{100 * lo:+.1f} to {100 * hi:+.1f}]"
