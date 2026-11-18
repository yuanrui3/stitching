# Draft for Gate 2: Stage 2–3 design and cost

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
