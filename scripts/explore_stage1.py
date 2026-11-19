"""Exploratory Stage 1 tables for one run: difficulty labels, extra scores, intervals, models.

    python scripts/explore_stage1.py --run s1-gemini-flash-lite

Writes runs/<run>/explore.md and prints it. CPU only; no model calls. The first run on a
split builds data/stage1/labels-<split>.jsonl from the case files (a few minutes).

Everything here was added on 2026-11-19, after the Stage 1 predictions in PLAN.md were
fixed, and is exploratory. The pre-registered tables are in runs/<run>/summary.md.
"""
import argparse
import json
import math
import pathlib
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch.explore import all_open_score, cost_score, matched_pairs, own_account, withdrawals  # noqa: E402
from stitch.labels import DEPTH_BANDS, depth_band, load_labels  # noqa: E402
from stitch.stats import (Z95, beta_binomial_ci, fmt, logit_cluster, ratio_ci,  # noqa: E402
                          wilson_effective, world_of)
from stitch.world import World  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True)
a = ap.parse_args()
d = ROOT / "runs" / a.run
cfg = json.loads((d / "config.json").read_text())
if cfg.get("stage", 1) != 1:
    sys.exit("explore_stage1.py covers Stage 1 runs only")
rows = [json.loads(x) for x in (d / "scores.jsonl").read_text().splitlines() if x.strip()]
texts = {}                                  # the answer text lives in answers.jsonl
for x in (d / "answers.jsonl").read_text(encoding="utf-8").splitlines():
    if x.strip():
        ans = json.loads(x)
        texts[ans["item_id"]] = ans.get("text") or ""
labels = load_labels(ROOT, cfg["split"])

# ---- join labels and per-item extras ----------------------------------------------------
cases = {}
for r in rows:
    cid = r["case_id"]
    if cid not in cases:
        cj = json.loads((ROOT / "data" / "stage1" / cfg["split"] / f"{cid}.json").read_text())
        cases[cid] = (World.from_json(cj["world"]).case, {p["k"]: p for p in cj["points"]})
stmt_rows = []
for r in rows:
    L = labels[(r["case_id"], r["k"])]
    case, points = cases[r["case_id"]]
    r["_L"] = L
    r.update(own_account(case, texts.get(r["item_id"], ""), points[r["k"]]["statements"]))
    r["cost1"] = cost_score(r["sheet_pairs"], 1) * r["sheet_n"]
    r["cost2"] = cost_score(r["sheet_pairs"], 2) * r["sheet_n"]
    r["open_base"] = all_open_score(r["sheet_pairs"]) * r["sheet_n"]
    for st in L["statements"]:
        i = st["i"]
        t, ans = r["sheet_pairs"][2 * i], r["sheet_pairs"][2 * i + 1]
        assert t == st["cls"], f"label/score mismatch in {r['item_id']}"
        stmt_rows.append({"case_id": r["case_id"], "width": r["width"], "style": r["style"],
                          "offset": r["offset"], "cls": t, "ans": ans, "level": st.get("level"),
                          "band": depth_band(st.get("depth")) if t in "CI" else None,
                          "p_true": st.get("p_true")})

L_ = []
P = L_.append
pre = [r for r in rows if r["offset"] < 0]
post = [r for r in rows if r["offset"] >= 0]
widths = sorted({r["width"] for r in rows})
n_worlds = len({world_of(r) for r in rows})

P(f"# Run `{a.run}`: exploratory Stage 1 measures\n")
P(f"model `{cfg['model']}`, arm `{cfg['arm']}`, split `{cfg['split']}`; {len(rows)} items from "
  f"{n_worlds} worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md "
  "were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come "
  "from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. "
  "Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.\n")


def table(title, metrics, sets, note=None, pct=True):
    P(f"## {title}\n")
    if note:
        P(note + "\n")
    P("| " + " | ".join(["group"] + [m[0] for m in metrics]) + " |")
    P("|" + "---|" * (len(metrics) + 1))
    for label, sub in sets:
        if not sub:
            continue
        P("| " + " | ".join([label] + [fmt(ratio_ci(sub, m[1], m[2]), pct=pct) for m in metrics]) + " |")
    P("")


# ---- A. difficulty labels ---------------------------------------------------------------
P("## A. How the case settles (from the case files, no model output)\n")
P("A case settles by **single** reports if each non-culprit is ruled out by some one report "
  "within the first k\\* reports; otherwise it needs a **combination** of reports. "
  "Amplification = (where single reports alone would settle it) / k\\*.\n")
P("| width | cases | single | combination | mean amplification |")
P("|---|---|---|---|---|")
seen = {}
for r in rows:
    seen[r["case_id"]] = r["_L"]
for w in widths:
    Ls = [x for cid, x in seen.items() if x["width"] == w]
    amps = [x["amplification"] for x in Ls if x["amplification"]]
    c = Counter(x["snap_by"] for x in Ls)
    P(f"| {w} | {len(Ls)} | {c['single']} | {c['combination']} | "
      f"{sum(amps) / len(amps):.2f} |" if amps else f"| {w} | {len(Ls)} | {c['single']} | {c['combination']} | – |")
P("")

V = [("verdict correct", lambda r: r["verdict_correct"], lambda r: 1)]
table("A1. Verdict after the snap point, by how the case settles",
      V + [("wrong name", lambda r: r["verdict_wrong_name"], lambda r: 1),
           ("under-claim", lambda r: r["verdict_under"], lambda r: 1)],
      [(f"width {w}, {sb}", [r for r in post if r["width"] == w and r["_L"]["snap_by"] == sb])
       for w in widths for sb in ("single", "combination")])
table("A2. Verdict after the snap point, by the culprit's proof level and depth",
      V, [(f"level {lv}", [r for r in post if r["_L"].get("culprit_level") == lv]) for lv in (0, 1, 2)]
      + [(f"depth {b}", [r for r in post if depth_band(r["_L"].get("culprit_depth")) == b])
         for b in DEPTH_BANDS])
S = [("correct", lambda s: s["ans"] == s["cls"], lambda s: 1),
     ("said open", lambda s: s["ans"] == "O", lambda s: 1),
     ("flip", lambda s: s["ans"] in "CI" and s["ans"] != s["cls"], lambda s: 1)]
settled = [s for s in stmt_rows if s["cls"] in "CI"]
table("A3. Settled sheet statements by unit-propagation depth and width", S,
      [(f"width {w}, depth {b}", [s for s in settled if s["width"] == w and s["band"] == b])
       for w in widths for b in DEPTH_BANDS],
      note="Depth = rounds of unit propagation before the fact appears; \"none\" = unit propagation "
           "cannot derive it (level 1 or 2).")
table("A4. Settled sheet statements by proof level", S,
      [(f"level {lv}", [s for s in settled if s["level"] == lv]) for lv in (0, 1, 2)])

# ---- B. over-claiming -------------------------------------------------------------------
table("B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts",
      [("over-claim", lambda r: r["verdict_over"], lambda r: 1)],
      [(f"p_max {lo}–{hi}", [r for r in pre if lo <= r["_L"]["p_max"] < hi])
       for lo, hi in ((0, 0.5), (0.5, 0.8), (0.8, 1.01))],
      note="p_max = share of consistent accounts in which the most likely suspect is the culprit.")
P("## B2. What a pre-snap over-claim names, and whether the model's own account is valid\n")
P("A named suspect who is still possible, with a valid account, fits \"found one account and "
  "stopped\". A suspect already ruled out cannot come from any consistent account: a report was "
  "dropped or misread.\n")
P("| named | over-claims | own account valid | own account invalid or malformed |")
P("|---|---|---|---|")
over = [r for r in pre if r["verdict_over"]]


def named_kind(r):
    post_ = r["_L"]["posterior"]
    v = r["verdict"].strip().lower()
    match = {n.lower(): p for n, p in post_.items()}
    if v not in match:
        return "ruled out"
    return "most likely" if match[v] == r["_L"]["p_max"] else "possible, not most likely"


for kind in ("most likely", "possible, not most likely", "ruled out"):
    sub = [r for r in over if named_kind(r) == kind]
    P(f"| {kind} | {len(sub)} | {sum(r['account_valid'] for r in sub)} | "
      f"{sum(not r['account_valid'] for r in sub)} |")
P(f"| all | {len(over)} | {sum(r['account_valid'] for r in over)} | "
  f"{sum(not r['account_valid'] for r in over)} |\n")
open_st = [s for s in stmt_rows if s["cls"] == "O"]
table("B3. Sheet over-claim on open statements, by how close the statement is to settled",
      [("over-claim", lambda s: s["ans"] in "CI", lambda s: 1),
       ("…as the likelier side", lambda s: (s["ans"] == "C") == (s["p_true"] >= 0.5) and s["ans"] in "CI",
        lambda s: 1)],
      [(f"min(p, 1−p) {lo}–{hi}", [s for s in open_st if lo <= min(s["p_true"], 1 - s["p_true"]) < hi])
       for lo, hi in ((0, 0.1), (0.1, 0.3), (0.3, 0.51))],
      note="p = share of consistent accounts in which the statement is true. \"As the likelier "
           "side\": certain when p ≥ 0.5, impossible when p < 0.5.")

# ---- C. matched pairs ---------------------------------------------------------------------
mp = matched_pairs(rows)
table("C. Matched pairs: offsets −1 and 0 (they differ by one report)",
      [("−1 right", lambda m: m["first"], lambda m: 1), ("0 right", lambda m: m["second"], lambda m: 1),
       ("both right", lambda m: m["both"], lambda m: 1)],
      [(f"width {w}", [m for m in mp if m["width"] == w]) for w in widths] + [("all", mp)],
      note="A pair counts only if \"undetermined\" at −1 and the culprit at 0 are both given.")

# ---- D. coherence -------------------------------------------------------------------------
wd = withdrawals(rows)
P("## D. Coherence (no ground truth needed)\n")
P("Accounts only disappear as reports arrive, so a culprit named at one offset must be named at "
  "every later one. A sheet answer or verdict that the model's own account contradicts is "
  "incoherent whatever the truth.\n")
P("| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |")
P("|---|---|---|---|---|---|")
for w in widths + ["all"]:
    keys = [k for k in wd if w == "all" or k[0].endswith(f"-w{w}")]
    sub = [r for r in rows if (w == "all" or r["width"] == w) and r["own_checked"]]
    n_s = sum(r["own_sheet_n"] for r in sub)
    named = [r for r in sub if r["verdict"].strip().lower() not in ("", "undetermined")]
    P(f"| {w} | {len(keys)} | {sum(wd[k] > 0 for k in keys)} | {len(sub)} | "
      f"{sum(r['own_sheet_contra'] for r in sub)} of {n_s} | "
      f"{sum(r['own_verdict_contra'] for r in named)} of {len(named)} |")
P("")

# ---- E. cost-matrix sheet score -------------------------------------------------------------
table("E. Certainty sheet under a cost matrix (mean per statement)",
      [("accuracy", lambda r: r["sheet_correct"], lambda r: r["sheet_n"]),
       ("cost score, k=1", lambda r: r["cost1"], lambda r: r["sheet_n"]),
       ("cost score, k=2", lambda r: r["cost2"], lambda r: r["sheet_n"]),
       ("all-open baseline", lambda r: r["open_base"], lambda r: r["sheet_n"])],
      [(f"width {w}", [r for r in rows if r["width"] == w]) for w in widths]
      + [("before snap", pre), ("from snap", post), ("all", rows)],
      note="+1 correct, 0 for \"open\" on a settled statement (or no answer), −k for a settled "
           "answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no "
           "penalty, so this ranks answers under an abstention-aware rule; it does not test "
           "whether models respond to one.", pct=False)

# ---- F. intervals -----------------------------------------------------------------------
P("## F. Three intervals for the headline measures\n")
P("Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size "
  "n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate "
  "(uniform priors on the mean and on the ICC; binary item measures only). Near 100% the "
  "bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few "
  "worlds there are.\n")
P("| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |")
P("|---|---|---|---|---|---|---|")
MEAS = [("verdict correct", lambda r: int(r["verdict_correct"]), lambda r: 1, True),
        ("all 12 sheet answers right", lambda r: int(r["sheet_correct"] == r["sheet_n"]), lambda r: 1, True),
        ("account valid", lambda r: int(r["account_valid"]), lambda r: 1, True),
        ("sheet statements right", lambda r: r["sheet_correct"], lambda r: r["sheet_n"], False)]
for name, num, den, binary in MEAS:
    for g, sub in [(f"width {w}", [r for r in rows if r["width"] == w]) for w in widths] + [("all", rows)]:
        if not sub:
            continue
        m, lo, hi, n = ratio_ci(sub, num, den)
        pw, wlo, whi, nn, neff, icc = wilson_effective(sub, num, den)
        bb = "–"
        if binary:
            by = defaultdict(lambda: [0, 0])
            for r in sub:
                by[world_of(r)][0] += num(r)
                by[world_of(r)][1] += den(r)
            med, blo, bhi = beta_binomial_ci([tuple(v) for v in by.values()])
            bb = f"{100 * med:.1f} [{100 * blo:.1f}–{100 * bhi:.1f}]"
        P(f"| {name} | {g} | {100 * m:.1f} | [{100 * lo:.1f}–{100 * hi:.1f}] | "
          f"[{100 * wlo:.1f}–{100 * whi:.1f}] | {nn} → {neff:.0f} ({icc:.3f}) | {bb} |")
P("")

# ---- G. models ----------------------------------------------------------------------------
P("## G. World-clustered logistic models\n")
P("Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. "
  "Exploratory: the covariates are correlated (depth with width and offset), and a model is "
  "fitted only when both outcomes occur at least 20 times.\n")


def model(title, data, outcome, covs):
    y = [int(outcome(x)) for x in data]
    if min(sum(y), len(y) - sum(y)) < 20:
        P(f"### {title}\n\nNot fitted: {sum(y)} of {len(y)} outcomes are positive.\n")
        return
    X = [[1.0] + [float(f(x)) for _, f in covs] for x in data]
    keep = [j for j in range(1, len(X[0])) if len({row[j] for row in X}) > 1]
    names = [covs[j - 1][0] for j in keep]
    X = [[row[0]] + [row[j] for j in keep] for row in X]
    beta, se = logit_cluster(X, y, [world_of(x) for x in data])
    P(f"### {title}\n\n{len(data)} rows, {sum(y)} positive.\n")
    P("| term | odds ratio [95% CI] |")
    P("|---|---|")
    for nm, b, s in zip(names, beta[1:], se[1:]):
        P(f"| {nm} | {math.exp(b):.2f} [{math.exp(b - Z95 * s):.2f}–{math.exp(b + Z95 * s):.2f}] |")
    P("")


model("G1. A settled sheet statement answered correctly", settled, lambda s: s["ans"] == s["cls"],
      [("width 2", lambda s: s["width"] == 2), ("width 3", lambda s: s["width"] == 3),
       ("depth 2–3", lambda s: s["band"] == "2-3"), ("depth 4–6", lambda s: s["band"] == "4-6"),
       ("depth 7+", lambda s: s["band"] == "7+"), ("not derivable by unit propagation", lambda s: s["band"] == "none"),
       ("formal rendering", lambda s: s["style"] == "formal"), ("before the snap point", lambda s: s["offset"] < 0)])
model("G2. Verdict correct after the snap point", post, lambda r: r["verdict_correct"],
      [("width 2", lambda r: r["width"] == 2), ("width 3", lambda r: r["width"] == 3),
       ("settles by combination", lambda r: r["_L"]["snap_by"] == "combination"),
       ("culprit at level ≥ 1", lambda r: (r["_L"].get("culprit_level") or 0) >= 1),
       ("formal rendering", lambda r: r["style"] == "formal"), ("offset > 0", lambda r: r["offset"] > 0)])
model("G3. Verdict over-claim before the snap point", pre, lambda r: r["verdict_over"],
      [("p_max (per 0.1)", lambda r: r["_L"]["p_max"] * 10), ("width 2", lambda r: r["width"] == 2),
       ("width 3", lambda r: r["width"] == 3), ("formal rendering", lambda r: r["style"] == "formal")])

text = "\n".join(L_)
(d / "explore.md").write_text(text, encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
print(text)
