# Gate 1: generator, ground truth, ceiling, pilot

Status as of 2026-11-15. Every number here comes from a command listed at the end.

## Findings first

1. **Generator, solver ground truth and translator ceiling work.**
   - 21 tests pass. They check the certain/impossible/open labels and the exact account counts against brute-force enumeration.
   - The translator ceiling (own parser plus SAT solver) scores **1434/1434** items on dev.
2. **Pilot subject is a stand-in.** The pilot ran on Google's `gemini-3.5-flash-lite` (free tier) instead of `claude-haiku-5-5`, because the Anthropic account has no credit yet.
   <!-- pilot-headline:start -->
   - Coverage: **478 of 478** dev items.
   - **Verdicts are over-claimed.** Before the snap point it names a culprit in 67–80% of items, most often one report before the snap (80%). After the snap it still names the wrong suspect 30–47% of the time.
   - **The certainty sheet is under-claimed.** It calls about 45% of settled statements "open", while over-claiming 13–24% of open ones.
   - **Accuracy falls with erasure width.**
     - Verdict: 57% / 36% / 29% at widths 1 / 2 / 3.
     - Certainty sheet: 72% / 54% / 52%.
   - **Formal rendering helps by about 11–12 points** on both verdict and sheet.
   - Only 13–34% of its accounts are valid.
   <!-- pilot-headline:end -->
3. **Anonymous testimony at width 3 rarely settles a case on its own.**
   - With alibis removed and every other true report kept, only 8 of 30 width-3 dev cases ever settle (21/30 at width 2, 27/30 at width 1).
   - With alibis, a named alibi is the report that settles 40 of 60 width-3 cases.
   - So width results will always be reported split by what settled the case. A no-alibi variant is not viable.
4. **Cost so far: $0 actually charged.**
   - The ledger books $2.94 at Google's paid-tier prices as a safety margin. Google's quota errors confirm the free tier.
   - No Anthropic call has been made.
5. **Cost risk for Gate 2.** At Batch prices, a full Stage 1 grid on `claude-opus-5-5` projects to roughly $48–150, against a $100 cap for the whole project. The 12-call Opus probe will narrow this once there is credit (see Cost).

## Gate 1 checklist

| Item | State |
|---|---|
| Generator (5 suspects, 5 rooms, 5 steps; 4 fragment types; widths 1–3) | done (`stitch/world.py`, `stitch/fragments.py`) |
| Solver ground truth per prefix: consistency, exact account counts, certain/impossible/open, snap point | done (`stitch/sat.py`, `stitch/count.py`) |
| Translator ceiling at 100% | done: 1434/1434 dev items |
| Three readable case files with solver answers | done: one world at all three widths ([w1](../docs/casefiles/s1-dev-000002-w1.md), [w2](../docs/casefiles/s1-dev-000002-w2.md), [w3](../docs/casefiles/s1-dev-000002-w3.md)) |
| Pilot results from the smallest model | stand-in done on Gemini Flash-Lite; Claude Haiku 5.5 pilot waits for credit |
| Related work | done ([docs/related.md](../docs/related.md)): no overlap with the four contributions |
| Predictions written before any model call | done ([PLAN.md](../PLAN.md)) |

## Ground truth on the 30 dev worlds

| | width 1 | width 2 | width 3 |
|---|---|---|---|
| snap point, median reports (q10–q90) | 23.5 (16–41) | 31 (12–61) | 40.5 (23–67) |
| distinct true clauses per case, median | 44 | 87 | 85 |
| accounts left at the snap point, median | 288 | 298 | 62 |
| snap triggered by an alibi (30 worlds / 60 worlds) | 4/30, 10/60 | 16/30, 32/60 | 19/30, 40/60 |
| cases that ever settle without alibis | 27/30 | 21/30 | 8/30 |

With no reports there are about 10^13 accounts. The exact counter (dynamic programming over suspects) agrees with blocking-clause enumeration in the tests.

## Pilot: `gemini-3.5-flash-lite`, arm "alone", dev worlds 0–9

**Settings**
- Thinking level `medium`, structured JSON output, `max_tokens` 32000, prompt `p1`.
- Each item asks for three things: a verdict, a 12-statement certainty sheet (4 certain, 4 impossible, 4 open by solver label), and one full account.
- Cells are % with 95% CIs from a cluster bootstrap over worlds.
- Full tables are in [runs/pilot-gemini-flash-lite/summary.md](../runs/pilot-gemini-flash-lite/summary.md).

<!-- pilot:start -->
**Calls**
- 478 answered, all parsed as JSON, all finished normally (`STOP`).
- Median tokens per call: 1,420 input and 2,674 output, thinking included (p90 4,831, max 8,489).

**Verdict and certainty sheet by distance to the snap point** (verdict over-claim is measured before the snap; wrong name after it)

| offset | verdict correct | verdict over-claim | verdict wrong name | sheet correct | sheet over-claim | sheet under-claim |
|---|---|---|---|---|---|---|
| −12 | 26 [14–38] | 74 [62–86] | – | 66 [58–72] | 13 [5–23] | 41 [35–46] |
| −6 | 30 [17–45] | 70 [55–83] | – | 59 [54–64] | 16 [9–24] | 50 [37–62] |
| −3 | 33 [25–43] | 67 [57–75] | – | 59 [53–67] | 18 [12–25] | 47 [35–58] |
| −1 | 20 [12–27] | 80 [73–88] | – | 58 [52–65] | 24 [15–34] | 44 [32–58] |
| 0 | 57 [45–68] | – | 30 [22–40] | 59 [52–66] | 19 [11–30] | 43 [32–54] |
| +1 | 53 [38–68] | – | 32 [20–43] | 57 [50–65] | 14 [8–20] | 48 [37–60] |
| +3 | 53 [42–63] | – | 35 [23–48] | 57 [50–63] | 14 [7–20] | 48 [37–58] |
| +8 | 52 [38–65] | – | 47 [33–60] | 58 [50–67] | 14 [6–23] | 44 [31–57] |

**By erasure width and rendering**

| | verdict correct | sheet correct | account valid |
|---|---|---|---|
| width 1 | 57 [47–65] | 72 [65–77] | 34 [21–47] |
| width 2 | 36 [29–44] | 54 [49–58] | 15 [8–25] |
| width 3 | 29 [17–41] | 52 [43–62] | 13 [2–29] |
| plain | 35 [28–42] | 53 [48–58] | 17 [8–29] |
| formal | 46 [39–54] | 65 [61–70] | 24 [14–35] |

**Other observations**
- **The over-claims are commitments, not slips.** In 321 of 388 answers that name a suspect, the model's own account places that suspect alone at the incident.
- **Alibis make width 3 look easier.** After the snap, width-3 verdicts are right 60% of the time when an alibi settled the case and 28% when anonymous reports did (40 and 40 items; no CI at this size). At width 1 the split makes little difference (75% against 72%); at width 2 it runs the other way (38% against 52%, 40 items each).
- **Snap lag:** in 7, 10 and 12 cases at widths 1, 2 and 3, the verdict never stays correct through the +8 rung.
<!-- pilot:end -->

**Early read on the predictions.** These are dev worlds and only one stand-in model; the predictions are scored on test worlds.
- **Prediction 1 (over-claiming peaks just before the snap point):** the pattern points that way (80% at −1 against 74% at −12), but the CIs overlap.
- **Prediction 2 (width 2 easier than width 3):** the verdict is 36% against 29%. The sheet is nearly level, 54% against 52%.
- **Prediction 4 (formal helps only a little):** formal is about +11 to +12 points, just outside the stated 0 to +10 band.

**Prompt.** The pilot showed no prompt defect: every answer parsed, every account was well formed, and nothing hit the token limit. Prompt `p1` is therefore frozen unchanged for the test worlds.

## Cost

**Spent so far** (ledger `runs/calls.jsonl`, one row per call)
- 482 Gemini calls: one smoke call, 478 answers, two connection resets booked at their worst case, and one quota refusal.
- Booked: $3.36 at paid-tier prices. Charged: $0 (free tier).
- Anthropic: $0.

**Stage 1 main grid, per model:** 30 test worlds × 3 widths × 8 ladder points × 2 renderings ≈ 1,440 items.

This projection is provisional. The Claude token counts are assumptions (input ≈ 1.9K; output 2–8K for Haiku, 3–10K for Opus) until the Haiku pilot and Opus probe measure them.

| model | per call | grid at standard prices | grid at Batch prices (−50%) |
|---|---|---|---|
| `claude-haiku-5-5` | $0.001–0.004 | $2–6 | $1–3 |
| `claude-opus-5-5` | $0.07–0.21 | $97–299 | $48–150 |
| `gemini-3.5-flash-lite` | $0 (free tier) | $0, ~3.5 days of daily quota | – |

**Implications**
- The Opus grid is the only line that threatens the $100 cap.
- The brief's rule is to cut repeats first, then worlds, and keep every dial. But Stage 1 already sits at the brief's minimum of 30 worlds.
- If the measured Opus cost is near the top of the range, Gate 2 will need a choice. The options include fewer ladder points for Opus, Opus on one rendering only, or a larger budget.

## Deviations from the brief

- **Pilot model:** Gemini Flash-Lite instead of Claude Haiku 5.5, because there is no Anthropic credit. The Haiku pilot runs when there is.
- **Top Claude model:** `claude-opus-5-5`, not `claude-fable-5-2` (owner's choice, on cost).
- **Gemini costs** are booked at paid-tier prices against the caps, although the free tier charges $0.
- **`docs/related.md`** is about one page, not half: each paper needed its own line on why it differs.

## Needs from the owner

- **Anthropic credit:** about $5 runs the Haiku pilot and the Opus probe. The rest of the budget is decided at Gate 2.

## Reproduce

```
.venv\Scripts\python -m pytest -q tests
.venv\Scripts\python scripts/build_stage1.py --split dev --n 30
.venv\Scripts\python scripts/run_ceiling.py --split dev
.venv\Scripts\python scripts/run_models.py --run pilot-gemini-flash-lite --phase pilot --model gemini-3.5-flash-lite --split dev --seeds 0-9 --workers 2
.venv\Scripts\python scripts/summarize_run.py --run pilot-gemini-flash-lite
```
