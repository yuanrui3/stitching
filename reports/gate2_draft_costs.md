# Draft for Gate 2: Stage 2–3 design and cost

> **Superseded on 2026-11-25.** The current Gate 2 draft is [`reports/gate2_draft.md`](gate2_draft.md), with costs re-projected from measured runs in [`reports/cost_projection.md`](cost_projection.md). The estimates below predate those measurements. In particular, "about $40 to finish Stage 1" did not price the Opus solver arm; the projection now puts finishing Stage 1 at $73–98. This file is kept for the record.

Status: draft, 2026-11-18. No model has seen a Stage 2 or Stage 3 item. The final version goes into the Gate 2 report together with the Stage 1 results; the numbers here will be redone with measured tokens from the first Stage 2–3 dev calls.

## What is built

| | Stage 2: the street | Stage 3: lying witnesses |
|---|---|---|
| World | 30 suspects, 12 places, 20 steps; 5 visible features | the Stage 1 house: 5 suspects, 5 rooms, 5 steps |
| Dials | width 1/2/3; size 100/300/1,000/3,000 reports; plain/formal | width 1/2/3; 0/1/2 liars among 6 witnesses; plain/formal |
| Items per world and width | 4 sizes × 2 points (N − 1, N) × 2 renderings = 16 | 3 liar counts × 2 renderings = 6 |
| Ground truth | SAT, as Stage 1; the case settles exactly at report N | MaxSAT (RC2) for the minimum liar set, kept only if unique and equal to the real liars; then SAT on the honest reports |
| Dev set | 10 worlds × 3 widths, ceiling 480/480 | 10 worlds × 3 widths × 3 liar counts, ceiling 180/180 |
| Test set | 10 worlds × 3 widths (building) | not built yet (takes seconds) |

## Prompt size (Claude input tokens, estimated)

Estimated from a characters-to-tokens fit on 1,432 Stage 1 Haiku calls (plain: 1,462 + 0.39 per character; formal: 1,003 + 0.63 per character). Haiku and Opus counted the same tokens on the same items.

| | plain | formal |
|---|---|---|
| Stage 2, 100 reports | ~9K | ~11K |
| Stage 2, 300 reports | ~16K | ~18K |
| Stage 2, 1,000 reports | ~39K | ~45K |
| Stage 2, 3,000 reports | ~108K | ~122K |
| Stage 3 (22–117 reports, median 54) | ~4.1K | ~5.3K |

## Cost at Batch prices, arm "alone"

Item counts: Stage 2, 10 test worlds × 3 widths × 16 = **480 items per model**. Stage 3, 30 test worlds × 3 widths × 6 = **540 items per model**.

Output tokens are not measured yet for these stages. The ranges assume Opus writes 4K–15K tokens on a Stage 2 item (its 600-cell account alone is about 2K) and about 1.2K on Stage 3 (as in Stage 1); Haiku 10K–30K and about 5K.

| | Haiku 5.5 | Opus 5.5 | Gemini Flash-Lite |
|---|---|---|---|
| Stage 2 | $5–12 (3,000-report items fall in Haiku's long-prompt tier) | $63–116 (input alone about $44) | $0, about 1–2 days of free quota |
| Stage 3 | about $1 | about $12 | $0, about 1 day of free quota |

## The budget problem

Claude spending so far: $4.45 charged. Still needed to finish Stage 1 on Claude: about $40. With the full Stage 2 design on Opus, the project's Claude total comes to roughly $125–185, above the $100 cap.

Ways to fit, for the owner to choose at Gate 2:

1. **Trim Opus in Stage 2.** Plain rendering only (the rendering dial is still tested in Stage 1, in Stage 3, and on Haiku and Gemini in Stage 2): 240 items, about $32–58. Also dropping the N − 1 point: 120 items, about $16–29.
2. **Raise the cap,** for example to $200 to match the renewing credit.
3. **Count Gemini at its actual cost.** The ledger books the free Gemini calls at paid-tier prices ($6.06 so far, likely $20–30 by the end). This does not change Claude spending, but it frees room under the cap as the ledger counts it.

## The with-solver arm at large sizes

The current `solve` tool takes the model's translation as JSON. That costs about 40–100 output tokens per report, which is fine at Stage 1's 20–90 reports but means 120K–300K output tokens per item at 3,000 reports: above the output limit and far above the budget.

Options:

- **A. Compact line format (recommended, with B).** One short line per report, for example `Ansel@bakery@3 | Brin@bakery@3`, with `!` for "not" and `&` for "and". About 10–15 tokens per report: about 45K output tokens at 3,000 reports. The translation is still entirely the model's.
- **B. Cap the solver arm's sizes.** Run with-solver at 100, 300 and 1,000 reports for Haiku and Gemini, and at 100 and 300 for Opus. Prediction 3 ("flat with the solver") is then tested over 100–1,000.
- **C. The tool parses the sentences and the model only resolves descriptions** (which people "someone tall in red" can be). Output stays small at any size, but the model no longer translates reports, so the arm would measure something narrower.
- **D. The model writes a translation program that runs in a sandbox.** This scales best, but needs a safe place to run code. Running model-written code on this desktop is not acceptable without the owner's say, and hosted code-execution tools have their own cost.

## Every open Gate 2 decision, in one list (collected 2026-11-19)

Each item has the recommendation and where the evidence is. All are design choices for Stages 2–3. Because no model has seen a Stage 2 or 3 item, each can still be made without touching results.

| # | Decision | Recommendation | Evidence |
|---|---|---|---|
| 1 | Fit the Stage 2–3 design under the $100 cap | Trim Opus in Stage 2: drop the formal rendering first, keep the N − 1 point, because N − 1 and N form matched pairs | above; `reports/Stitching math research.md` |
| 2 | With-solver arm at 100–3,000 reports | A + B: compact line format, with-solver sizes capped at 1,000 (Haiku, Gemini) and 300 (Opus) | above; `reports/math_notes.md` §6 (≥ 19 bits per report) |
| 3 | Make dropped reports visible in the solver arm | Number every report; the tool refuses a translation that leaves any number out, and coverage is scored. A dropped report keeps the formula satisfiable, so the solver cannot notice it | Haiku solver pilot; DRIFT-Bench in the research report |
| 4 | Keep the certainty sheet discriminating | Rebuild the Stage 2–3 sheets (CPU only) so at least 4 of the 8 settled statements need a refutation step (level ≥ 1) or ≥ 4 rounds of unit propagation. In Stage 1, 86–97% of settled facts are level 0, and Haiku is at 99% | `reports/math_notes.md` §3; `runs/*/explore.md` |
| 5 | Stage 3 liars who contradict themselves (26–29% of liars) | Keep them in the main split and report them apart (already built into the scoring). Optionally add a harder split where each liar's own reports are consistent | `reports/math_notes.md` §5 |
| 6 | Stage 3 depth | Checking every pair of witnesses already finds 97% of liar sets; only 17 of 180 test cases with liars need three-witness conflicts. Optionally add a split built only from such cases | `reports/stage3_baselines.md` |
| 7 | Stage 2 at width 1 | Sizes 1,000 and 3,000 hold the same 965 distinct facts (68% repeats at 3,000). Keep it, and analyse that pair as a length-only control | `reports/math_notes.md` §6 |
| 8 | Stage 2 settling report always last | Keep the prefix design and print the caveat next to every Stage 2 result. A shuffled-position control would cost extra items | `reports/math_notes.md` §6 |
| 9 | Intervals for small cells | Report Wilson (effective n) and the world-clustered Beta-Binomial beside the pre-registered bootstrap wherever a cell has ≤ 10 worlds or sits at the ceiling (implemented for Stage 1) | `runs/*/explore.md` §F |
