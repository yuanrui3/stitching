"""Exploratory per-item scores for Stage 1 (added 2026-11-19; not pre-registered).

All of these are computed from answers already scored; none needs a model call.

  cost_score        certainty sheet under a cost matrix: +1 correct, 0 under-claim or missing,
                    -k over-claim (open -> certain/impossible) or flip (certain <-> impossible)
  own_account       does the model's own account contradict its own verdict or sheet answers?
  withdrawals       the set of consistent accounts only shrinks as reports arrive, so a culprit
                    named at one ladder offset must still be named at every later offset
  matched pairs     offsets -1 and 0 of one case and rendering differ by one report; a pair
                    counts as right only if both verdicts are right
"""
from __future__ import annotations

from collections import defaultdict

from .score import ANS, account_from_answer, extract_json
from .world import Case


def cost_score(sheet_pairs: str, k: float) -> float:
    """Mean per-statement score; sheet_pairs is the scorer's 'TA' string (truth, answer)."""
    total, n = 0.0, len(sheet_pairs) // 2
    for i in range(n):
        t, a = sheet_pairs[2 * i], sheet_pairs[2 * i + 1]
        if a == t:
            total += 1
        elif t == "O" and a in "CI":
            total -= k
        elif t in "CI" and a in "CI":
            total -= k                      # flip
        # under-claim (settled -> open) and missing ('-') score 0
    return total / n if n else 0.0


def all_open_score(sheet_pairs: str) -> float:
    """The cost score (any k) of answering "open" to every statement."""
    n = len(sheet_pairs) // 2
    return sum(sheet_pairs[2 * i] == "O" for i in range(n)) / n if n else 0.0


def own_account(case: Case, text: str, statements: list) -> dict:
    """Contradictions between a model's account and its own other answers.

    statements: the point's [s, r, t, class] list, in prompt order (S1..S12).
    Only checked when the account is well formed; validity against the reports is not needed.
    """
    ans = extract_json(text or "")
    ans = ans if isinstance(ans, dict) else {}
    tt = account_from_answer(case, ans.get("account"))
    out = {"own_checked": tt is not None, "own_sheet_contra": 0, "own_sheet_n": 0,
           "own_verdict_contra": False}
    if tt is None:
        return out
    given = ans.get("statements") if isinstance(ans.get("statements"), dict) else {}
    for i, (s, r, t, _) in enumerate(statements, 1):
        a = ANS.get(str(given.get(f"S{i}", "")).strip().lower())
        if a in ("C", "I"):
            out["own_sheet_n"] += 1
            holds = tt[s][t] == r
            out["own_sheet_contra"] += int(holds != (a == "C"))
    v = str(ans.get("culprit", "")).strip().lower()
    named = next((s for s, n in enumerate(case.names) if n.lower() == v), None)
    if named is not None:
        ri, ti = case.incident
        out["own_verdict_contra"] = tt[named][ti] != ri
    return out


def withdrawals(rows: list[dict]) -> dict[tuple[str, str], int]:
    """Per (case_id, style): ordered offset pairs o < o' where a culprit named at o is not named at o'."""
    by = defaultdict(dict)
    for r in rows:
        by[(r["case_id"], r["style"])][r["offset"]] = str(r.get("verdict", "")).strip().lower()
    out = {}
    for key, pts in by.items():
        offs = sorted(pts)
        n = 0
        for i, o in enumerate(offs):
            v = pts[o]
            if not v or v == "undetermined":
                continue
            n += sum(pts[o2] != v for o2 in offs[i + 1:])
        out[key] = n
    return out


def matched_pairs(rows: list[dict], lo: int = -1, hi: int = 0) -> list[dict]:
    """One row per (case_id, style) holding both offsets: {case_id, style, width, both, first, second}."""
    by = defaultdict(dict)
    for r in rows:
        by[(r["case_id"], r["style"])][r["offset"]] = r
    out = []
    for (cid, style), pts in by.items():
        if lo in pts and hi in pts:
            a, b = pts[lo], pts[hi]
            out.append({"case_id": cid, "style": style, "width": a["width"],
                        "first": bool(a["verdict_correct"]), "second": bool(b["verdict_correct"]),
                        "both": bool(a["verdict_correct"] and b["verdict_correct"])})
    return out
