# Gate 2 (draft)

Status: **decided 2026-12-18.** The owner approved scenario E. Gemini moves to a new free-tier key and is booked at its actual $0 from then on. Design decisions 2–3 (compact solver format), 4 (harder Stage 3 sheets) and 9 (extra intervals) are adopted; 5, 7 and 8 stay as built; the optional splits are skipped. Progress after the decision is in `LOG.md`.

Original status: ready for the owner's decision, 2026-12-17. Per the brief, Gate 2 is `reports/stage1.md` plus projected Stage 2–3 costs; then work stops until the owner approves. No model had seen a Stage 2 or Stage 3 item.

**Stage 1 is complete within the budget.**
- **Done:** the full grid for all three models (1,432 items each, 30 worlds per cell); the solver arm for Haiku and Gemini; the effort check for Haiku and for Gemini (221 of 240 items).
- **Not run, for lack of budget:** Opus's solver arm and Opus's effort check. Opus is at the ceiling with Haiku, and the solver did not change Haiku's results, so these are the Stage 1 pieces that would have told us least.

## 1. Stage 1 results

The full findings are at the top of [`reports/stage1.md`](stage1.md). In short:

- **Both Claude models are at the ceiling.**
  - Haiku: 99% verdicts, 95% full sheets, 99% valid accounts.
  - Opus: 99% verdicts, 96% full sheets, 99% valid accounts.
  - Stage 1 does not separate them. Predictions 1, 2 and 4 mostly fail for want of movement; prediction 4 holds for Opus (+0.3 points).
- **Thinking harder helps Haiku only a little:** fully right 94.2% → 96.7% (+2.5 points [+0.8, +4.6]).
- **Gemini at default effort is far from the ceiling** (36% verdicts). It over-claims before the snap point on 78% of items, and often names suspects the reports already rule out.
- **Proof depth explains the difficulty better than erasure width does.**
- **Gemini's two levers are large:**
  - more thinking (`high`): verdicts 33% → 82%;
  - the solver tool: fully right 10% → 91%.
- **The solver does nothing for Haiku** (94% → 94%).
- **Translations into the tool lose few reports, but those few decide the errors:** fully right 99% (Haiku) and 93% (Gemini) when the translation preserves the answers, against 44% and 30% when it doesn't.

## 2. Money

From [`reports/cost_projection.md`](cost_projection.md), generated from measured runs:

- **Spent:**
  - Claude: $38.66 charged (round 1 $26.38; finishing the Opus grid $6.32).
  - Gemini: $27.72 booked at paid-tier prices. The actual charge is $0 on the free tier, plus whatever Google's prepaid credit covered on 2026-11-25.
- **Left:** about $3.68 of the owner's Claude credit.
- **Cost of the design as written:** Stages 2–3 would cost $81–122 of Claude (both renderings, arm alone). Opus writes 1,529 output tokens per item on average, against the 899 its 12-item probe suggested.

| scenario | Claude total for the project |
|---|---|
| A. The full design | $174–234 |
| B. The full design with the Opus solver arm on plain items only | $152–209 |
| C. Trimmed: Opus Stage 2 plain only up to 1,000 reports; Opus Stage 3 plain only; Haiku in full | $83–109 |
| D. As C, without the Opus solver arm in Stage 1 | $70–94 |
| **E. Haiku only in Stages 2–3** (Stage 3 in full; Stage 2 plain, up to 1,000 reports); Gemini free; no more Opus | **$40–41** (new spend about $1.40–2.50) |

**Only E fits the money that is left.** What E gives up:
- **No top model after Stage 1.** Stages 2–3 test Haiku and Gemini only.
- **No Haiku at 3,000 reports.** Those prompts fall in Haiku's 5× long-prompt price tier (about $2.20–3.00 more for plain). So prediction 3, which compares 100 with 3,000 reports, could be judged for Gemini alone, and only if its free tier still works.
- **Haiku's Stage 2 is plain rendering only.** The rendering dial stays tested in Stage 1, in Stage 3, and on Gemini in Stage 2.
- **Stage 2's with-solver arm is Gemini only.** Haiku's would cost about $8 even in the compact format (decision 2), so prediction 3's "flat with the solver" part would also rest on Gemini.

**Recommendation:**
- With no more money: E, with Gemini's Stage 2–3 on the free tier.
  - Check AI Studio first. Google refused calls on 2026-11-25 because its prepaid credit ran out.
  - Count Gemini at its actual $0 in the ledger, which today books $27.72 at paid-tier prices against the $100 cap.
- If more credit comes later: D (about $32–56 more) restores Opus in Stages 2–3.

**Owner decisions:**
- **(a)** scenario E, or more money for D or B;
- **(b)** whether Gemini counts at its actual cost;
- **(c)** which of the design decisions below to adopt.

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
