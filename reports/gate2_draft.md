# Gate 2 (draft)

Status: draft, updated 2026-12-17 after round 1 of Claude spending. Per the brief, Gate 2 is `reports/stage1.md` plus projected Stage 2–3 costs; then work stops until the owner approves. No model has seen a Stage 2 or Stage 3 item.

**Missing before this can be final:**
- the rest of the Opus grid: 1,150 of 1,432 items are done, and the remaining 282 cost about $6–7;
- Opus's solver arm and effort check, if kept (section 2).

Haiku's effort check is done. Everything else for Stage 1 is done too.

## 1. Stage 1 so far

The full findings are at the top of [`reports/stage1.md`](stage1.md). In short:

- **Haiku is at the ceiling** (99% verdicts, 95% full sheets), so predictions 1, 2 and 4 fail for want of movement.
- **Opus is at the ceiling too** on its first 1,150 items (99% verdicts, 95% full sheets, 99% valid accounts). Stage 1 does not separate the two Claude models.
- **Thinking harder helps Haiku only a little:** fully right 94.2% → 96.7% (+2.5 points [+0.8, +4.6]).
- **Gemini at default effort is far from it** (36% verdicts). It over-claims before the snap point on 78% of items, and often names suspects the reports already rule out.
- **Proof depth explains the difficulty better than erasure width does.**
- **Gemini's two levers are large:**
  - more thinking (`high`): verdicts 33% → 82%;
  - the solver tool: fully right 10% → 91%.
- **The solver does nothing for Haiku** (94% → 94%).
- **Translations into the tool lose few reports, but those few decide the errors:** fully right 99% (Haiku) and 93% (Gemini) when the translation preserves the answers, against 44% and 30% when it doesn't.

## 2. Money comes first, and it now affects Stage 1 too

From [`reports/cost_projection.md`](cost_projection.md), generated from measured runs:

- **Spent so far:**
  - Claude: $32.35 charged ($26.38 of it in round 1).
  - Gemini: $27.72 booked at paid-tier prices. The actual charge is $0 on the free tier, plus whatever Google's prepaid credit covered on 2026-11-25.
- **Opus costs more than the probe suggested.** Measured on 1,150 test items, Opus writes 1,529 output tokens per item on average, not the probe's 899.
- **Finishing Stage 1 as planned costs $61–81 of Claude.** The Opus solver arm alone is $45–53: each turn re-sends the prompt, and multi-turn calls cannot use the half-price Batch API.
- **The full project would cost $174–235 of Claude**, against a $100 cap that the ledger already counts at $60.07 (Gemini included).

| scenario | Claude total for the project |
|---|---|
| A. The full design | $174–235 |
| B. The full design with the Opus solver arm on plain items only | $152–210 (over $200 at the high end) |
| C. Trimmed: the Opus solver arm on 60 plain items; Opus Stage 2 plain only up to 1,000 reports; Opus Stage 3 plain only; Haiku in full | $83–111 (no longer fits $100 at the high end) |
| D. As C, without the Opus solver arm in Stage 1 | $70–96 (fits $100 if Gemini is counted at its actual $0) |

All four keep the full Opus Stage 1 grid and Haiku's full Stage 2–3 design.

**Recommendation:**
- **Finish the Opus grid next** (282 items, about $6–7 by Batch). It is in every scenario.
- **Then choose:**
  - B, if the cap can rise to about $210;
  - D, if the $100 cap stands. D also needs the ledger to count Gemini at its actual cost; today it books paid-tier prices. Dropping the Opus solver arm loses the least. Opus is at the ceiling like Haiku, and the solver did not change Haiku's results.

**Owner decisions:**
- **(a)** the cap: $100, $200, or about $210 for scenario B in full;
- **(b)** whether Gemini counts at its actual cost;
- **(c)** scenario A, B, C or D.

## 3. Design decisions for Stages 2–3

Each can still be made without touching results. Evidence is in [`reports/math_notes.md`](math_notes.md), [`reports/stage3_baselines.md`](stage3_baselines.md) and [`reports/translation_drops.md`](translation_drops.md).

| # | Decision | Recommendation |
|---|---|---|
| 1 | Where to trim Opus in Stage 2, if trimming | Drop the formal rendering first and keep the N − 1 point: N − 1 and N form matched pairs, and the rendering dial is still tested by Stage 1, Haiku and Gemini |
| 2 | The solver arm at 100–3,000 reports | **Priced (2026-12-07, `reports/cost_projection.md`):** the current JSON translation fits in one 32,000-token turn only at 100 reports. The draft compact format (`stitch/solver_tool3.py`, about 5× smaller) fits at 100 and 300 reports, in 100 of 120 items at 1,000, and never at 3,000. Recommended: the compact format with Haiku and Gemini at 100–1,000 reports (Haiku about $8). For Opus, 100–300 reports would cost about $56, because each turn re-sends the long prompt at full price. So either Opus at 100 reports only (about $20, or about $10 plain only) or no Opus solver arm in Stage 2 |
| 3 | Make lost reports visible in the solver arm | **New evidence:** Haiku drops whole blocks of plain-English reports in a few items; Gemini mistranslates plain-English absences. Number every report, and have the tool refuse a translation that leaves a number out. Give absences ("nobody was in X") their own form in the tool. Score fidelity by meaning, as in `scripts/translation_drops.py`, beside the pre-registered syntactic count |
| 4 | Keep the certainty sheet discriminating | **Narrowed (2026-12-07, `reports/sheet_difficulty.md`):** Stage 2's sheets are already hard, with 4.6–4.8 of 8 settled statements needing a refutation step or ≥ 4 propagation rounds, so no change is needed there. Stage 3's sheets average 2.4, and 74% of its test cases have at least 4 such facts to choose from. Recommended: rebuild Stage 3's sheets only (CPU), taking up to 4 hard settled statements where they exist |
| 5 | Stage 3 liars who contradict themselves (26–29%) | Keep them and report them apart (already in the scoring). Optionally, a harder split without them |
| 6 | Stage 3 depth | Checking every pair of witnesses already finds 97% of liar sets. Optionally, a split of cases that need three-witness conflicts |
| 7 | Stage 2 at width 1 | Keep it; analyse 1,000 vs 3,000 reports as a length-only control (already in the scoring) |
| 8 | Stage 2's settling report is always last | Keep it, with the caveat printed next to every Stage 2 result |
| 9 | Intervals for small cells | Report Wilson and Beta-Binomial intervals beside the pre-registered bootstrap (done for Stage 1) |

Decisions 3 and 4 mean code changes (a new solver tool version, rebuilt sheets). Both would be tested on dev worlds and frozen before any test run, as Stage 1 was.

## 4. Already fixed before any data

- **Stage 2:** prediction 3's scoring details, the size tables, the N − 1 / N matched pairs and the width-1 control (PLAN.md; `stitch/stage2_summary.py`).
- **Stage 3:** liar scoring, routes, liar kinds and prediction 5 as written (PLAN.md; `stitch/liar_labels.py`, `stitch/stage3_summary.py`).

## 5. What the owner is asked to approve

1. The budget: cap, Gemini accounting and scenario (section 2).
2. Decisions 1–9 (section 3), or any subset.
3. Starting Stage 2 and Stage 3 runs once Stage 1 is final. No model sees a Stage 2 or 3 item before this approval.
