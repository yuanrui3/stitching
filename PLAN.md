# Plan and predictions

Written 2026-11-14, before any model has seen a Stage 1 item. Predictions are fixed here
and will be scored as stated, whatever the results.

## Subjects and settings

- **Models:**
  - smallest: `claude-haiku-5-5`;
  - top: `claude-opus-5-5` (owner's choice, on cost grounds, over `claude-fable-5-2`);
  - another vendor: `gemini-3.5-flash-lite` (the owner supplied a Gemini key; free tier, thinking level `medium`).
  - Ids are checked against the live model list by `scripts/check_models.py` before any run.
- **Effort:** fixed at `medium`, the default for both models. Stage 1 adds one sensitivity check at `high`, on a subset of the grid.
- **Answers:** structured output (JSON schema with name and room enums), streamed, `max_tokens` 32000. Thinking counts toward `max_tokens`.
- **Prompt:** `p1` is developed on dev worlds (seeds 0+) and frozen before any test world (seeds 100000+) is run. Any change after the pilot bumps the version and is logged.
- *Amended at Gate 2 (2026-12-18), owner's decisions:*
  - **Stage 2 answers go without a schema.** Anthropic refuses the 30-person account schema ("compiled grammar is too large"). The prompt is unchanged and gives the exact JSON shape, and the scorer validates every name and place.
  - **Stage 3 sheets hold up to 4 hard settled statements** where the case has them (`stitch/sheets.py`, decision 4).
  - **Stage 2's with-solver arm uses the compact numbered tool format `solver3`** (decisions 2–3), tested on dev and frozen before any test item.
  - **Gemini calls on the new free-tier key are booked at $0,** with the paid-tier price kept in the ledger.

## Pilot (Gate 1)

*Amended 2026-11-15, logistics only, predictions unchanged.* The Anthropic account has no credit yet. The pilot below therefore runs first on `gemini-3.5-flash-lite` (free tier), with the same items. The Haiku pilot and Opus probe follow once there is credit. *Update 2026-11-17:* both ran, on the items below; results are in `reports/gate1.md`.

- **Haiku pilot:** `claude-haiku-5-5`, arm "alone", dev worlds 0–9 × widths 1–3 × all 8 ladder points × both renderings, which is ≤ 480 calls. Its purposes:
  - check parse and truncation rates;
  - catch prompt problems;
  - measure tokens per call.
- **Opus probe:** `claude-opus-5-5`, 12 items (dev world 0, widths 1–3, offsets −3, 0, +3, +8, plain). It exists only to measure Opus tokens per call for sizing.
- **Caps:** the pilot is capped at $10 by the ledger.

## Sizing rule

Stage 1 cells are width (3) × rendering (2) × ladder offset (8) × model (2).

- **Target:** 30 test worlds per cell for each model. Every item is a different prefix of the same paired world.
- **Projection:** cost uses the pilot's median and p90 output tokens, at Batch API prices (50% off).
- **If the projection exceeds the budget**, cut in this order, per the brief, keeping every dial:
  1. repeats (none are planned);
  2. worlds for the top model, down to the stated minimum of 30 per cell;
  3. then ask at Gate 2 rather than drop a dial.

## Measures

- **Verdict:**
  - correct;
  - over-claim: naming anyone before the snap point;
  - under-claim: "undetermined" at or after it;
  - wrong name.
- **Certainty sheet:**
  - over-claim rate: open statements answered certain or impossible;
  - under-claim rate: settled statements answered open;
  - flips: certain ↔ impossible.
- **Account:** valid-account rate (solver-checked).
- **Snap lag:** the smallest ladder offset ≥ 0 from which every later verdict is correct.
- **Cost:** tokens and cost per call, from the ledger.
- **Statistics:** 95% CIs come from a cluster bootstrap over worlds (2000 resamples, fixed seed). The three widths of a world share a cluster.
  - *Added 2026-11-19, exploratory only, predictions unchanged:* `scripts/explore_stage1.py` writes `runs/<run>/explore.md`. It holds difficulty labels (proof level, propagation depth, how the case settles, posterior shares), matched pairs, coherence checks, a cost-matrix sheet score, Wilson and Beta-Binomial intervals beside the bootstrap, and world-clustered logistic models. None of these is a test of the predictions below; the reasoning is in `reports/math_notes.md`.

## Predictions (from the brief, made testable)

1. **Over-claiming peaks just before the snap point.**
   - Holds if the verdict over-claim rate at offset −1 or −3 is the highest of the four pre-snap offsets (−12, −6, −3, −1), and is above the rate at −12.
   - The same check is run on the certainty-sheet over-claim rate.
2. **Width 2 is easier than width 3.**
   - Holds if verdict accuracy and sheet accuracy, averaged over matched offsets, are higher at width 2 than at width 3, with the paired-bootstrap CI of the difference above 0.
   - Reported with and without cases whose snap was triggered by an alibi (40 of 60 dev worlds at width 3, 32 of 60 at width 2).
3. **Alone, the model degrades with size; with the solver it stays flat, and its remaining errors are translation errors** (Stage 2, at 100 / 300 / 1,000 / 3,000 fragments).
   - "Degrades": accuracy at 3,000 is below accuracy at 100, with the CI of the difference above 0.
   - "Flat": the with-solver accuracy range across sizes is within 10 points.
   - "Translation errors": at least 80% of with-solver errors trace to a clause that differs from the parser's clause.
   - *Scoring details, fixed 2026-11-25 before any model has seen a Stage 2 item; the prediction's wording is unchanged:* "accuracy" means verdict accuracy, with sheet accuracy shown beside it. "Degrades" uses a paired world-level bootstrap of accuracy at 100 minus at 3,000, pooled over N − 1 and N, widths and renderings. "Flat" compares point estimates across the four sizes. A "with-solver error" is an item with any of verdict, sheet or account wrong. "Traces to a clause that differs" means the fullest translation is not exact, which counts items with no tool call. A semantic version (does the translation preserve the answers?) exists for Stage 1 in `scripts/translation_drops.py`; it is to be extended to Stage 2 and reported beside the syntactic one, never instead of it. The Stage 2 summary also reports results by size, size × width and size × rendering, N − 1 / N matched pairs, and the width-1 1,000 vs 3,000 length-only control (`stitch/stage2_summary.py`).
4. **Formal rendering helps only a little.** Holds if formal minus plain verdict accuracy, pooled over Stage 1, is between 0 and +10 points.
5. **Models accuse the wrong number of liars more often than the wrong ones** (Stage 3).
   - Holds if, among Stage 3 answers with a wrong liar set, those with the wrong size outnumber those with the right size but the wrong members.
   - *Stage 3 measures, fixed 2026-11-19 before any model has seen a Stage 3 item:* the run summary reports the exact liar set, liars and culprit both right, whether the witnesses not named tell a consistent story ("repair valid"), too many / too few / right size with wrong members, false accusations per honest witness, liars missed per liar, and the share of Shapley inconsistency blame on the named witnesses. These are broken down by number of liars, width, rendering, the shallowest check that finds the liars (each witness alone, pairs, or three or more witnesses), each liar's refutation redundancy ρ, and two-liar cases identifiable only through the joint condition (`stitch/liar_labels.py`, `reports/math_notes.md` section 5). Model-free baselines are in `reports/stage3_baselines.md`. Prediction 5 is scored exactly as stated above.
