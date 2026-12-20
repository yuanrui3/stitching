"""Tables for one run (percentages with 95% world-cluster bootstrap CIs).

    python scripts/summarize_run.py --run pilot-haiku

Writes runs/<run>/summary.md and prints it.
"""
import argparse
import json
import pathlib
import statistics
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch.stats import fmt, ratio_ci, snap_lags  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
d = ROOT / "runs" / ("dryrun" if a.dry_run else "") / a.run
rows = [json.loads(x) for x in (d / "scores.jsonl").read_text().splitlines() if x.strip()]
cfg = json.loads((d / "config.json").read_text())
L = []
P = L.append

P(f"# Run `{a.run}`\n")
P(f"model `{cfg['model']}`, effort `{cfg['effort']}`, arm `{cfg['arm']}`, split `{cfg['split']}` "
  f"worlds {cfg['seeds']}, prompt `{cfg['prompt_version']}`. Cells: % [95% CI], CIs resample worlds.\n")

n = len(rows)
cost = sum(r["cost_usd"] for r in rows)
P("## Calls and cost\n")
P(f"- items answered: {n}; worlds: {len({r['case_id'].rsplit('-w', 1)[0] for r in rows})}")
P(f"- stop reasons: {dict(Counter(r['stop_reason'] for r in rows))}")
P(f"- JSON parsed: {sum(r['parse_ok'] for r in rows)}/{n}")
if n:
    it = [r["input_tokens"] for r in rows]
    ot = [r["output_tokens"] for r in rows]
    P(f"- input tokens per call: median {statistics.median(it):.0f}, max {max(it)}")
    P(f"- output tokens per call (incl. thinking): median {statistics.median(ot):.0f}, "
      f"p90 {sorted(ot)[int(0.9 * (n - 1))]}, max {max(ot)}")
    P(f"- cost: total ${cost:.4f}, per call ${cost / n:.5f}\n")


def table(title, metrics, group_key, groups, label=str):
    P(f"## {title}\n")
    P("| " + " | ".join(["group"] + [m[0] for m in metrics]) + " |")
    P("|" + "---|" * (len(metrics) + 1))
    for g in groups:
        sub = [r for r in rows if group_key(r) == g]
        if not sub:
            continue
        P("| " + " | ".join([label(g)] + [fmt(ratio_ci(sub, m[1], m[2])) for m in metrics]) + " |")
    P("")


pre = lambda r: r["offset"] < 0  # noqa: E731
post = lambda r: r["offset"] >= 0  # noqa: E731
VERDICT = [
    ("verdict correct", lambda r: r["verdict_correct"], lambda r: 1),
    ("over-claim (pre-snap)", lambda r: r["verdict_over"], lambda r: pre(r)),
    ("under-claim (post-snap)", lambda r: r["verdict_under"], lambda r: post(r)),
    ("wrong name (post-snap)", lambda r: r["verdict_wrong_name"], lambda r: post(r)),
]
SHEET = [
    ("sheet correct", lambda r: r["sheet_correct"], lambda r: r["sheet_n"]),
    ("over-claim (open→settled)", lambda r: r["sheet_over"], lambda r: r["sheet_n_open"]),
    ("under-claim (settled→open)", lambda r: r["sheet_under"], lambda r: r["sheet_n_settled"]),
    ("flip (C↔I)", lambda r: r["sheet_flip"], lambda r: r["sheet_n_settled"]),
]
ACCOUNT = [("account valid", lambda r: r["account_valid"], lambda r: 1),
           ("account well-formed", lambda r: r["account_wellformed"], lambda r: 1)]

if cfg.get("stage", 1) == 3:
    from stitch.stage3_summary import stage3_tables
    stage3_tables(rows, cfg, ROOT, table, P, fmt, ratio_ci, dry_run=a.dry_run)
else:
    offsets = sorted({r["offset"] for r in rows})
    widths = sorted({r["width"] for r in rows})
    styles = sorted({r["style"] for r in rows})
    off_lbl = lambda o: f"{o:+d}"  # noqa: E731
    table("Verdict by distance to the snap point", VERDICT, lambda r: r["offset"], offsets, off_lbl)
    table("Verdict by erasure width", VERDICT, lambda r: r["width"], widths, lambda w: f"width {w}")
    table("Certainty sheet by distance to the snap point", SHEET, lambda r: r["offset"], offsets, off_lbl)
    table("Certainty sheet by erasure width", SHEET, lambda r: r["width"], widths, lambda w: f"width {w}")
    table("Account by erasure width", ACCOUNT, lambda r: r["width"], widths, lambda w: f"width {w}")
    table("Everything by rendering", VERDICT[:1] + SHEET[:1] + ACCOUNT[:1], lambda r: r["style"], styles)

    if cfg.get("arm") == "solver":
        TOOL = [("used the tool", lambda r: r.get("n_tool_calls", 0) > 0, lambda r: 1),
                ("last translation exact", lambda r: bool(r.get("translation_exact")), lambda r: 1),
                ("item fully right", lambda r: r["verdict_correct"] and r["sheet_correct"] == r["sheet_n"]
                 and r["account_valid"], lambda r: 1)]
        table("Tool use by erasure width", TOOL, lambda r: r["width"], widths, lambda w: f"width {w}")
        table("Tool use by rendering", TOOL, lambda r: r["style"], styles)
        wrong = [r for r in rows if not (r["verdict_correct"] and r["sheet_correct"] == r["sheet_n"]
                                         and r["account_valid"])]
        P(f"- turns per item: median {statistics.median(r.get('turns') or 0 for r in rows):.0f}, "
          f"max {max(r.get('turns') or 0 for r in rows)}; tool calls with input errors: "
          f"{sum(r.get('n_tool_errors', 0) for r in rows)}")
        P(f"- items with any error: {len(wrong)}; of these, last translation not exact: "
          f"{sum(not r.get('translation_exact') for r in wrong)} (prediction 3 counts this share)\n")

    if cfg.get("stage", 1) == 1:  # Stage 2 asks only N - 1 and N per size: see its matched pairs
        P("## Snap lag\n")
        P("Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).\n")
        lags = snap_lags(rows)
        for w in widths:
            c = Counter("never" if v is None else f"{v:+d}" for (cid, _), v in lags.items()
                        if cid.endswith(f"-w{w}"))
            P(f"- width {w}: {dict(sorted(c.items()))}")
        P("")
if cfg.get("stage", 1) == 2:
    from stitch.stage2_summary import stage2_tables
    stage2_tables(rows, cfg, table, P, fmt, ratio_ci, dry_run=a.dry_run)
text = "\n".join(L)
(d / "summary.md").write_text(text, encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")
print(text)
