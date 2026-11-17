# Gate 1: generator, ground truth, ceiling, pilot

Status as of 2026-11-17. Every number here comes from a command listed at the end.

## Findings first

1. **Generator, solver ground truth and translator ceiling work.**
   - 21 tests pass. They check the certain/impossible/open labels and the exact account counts against brute-force enumeration.
   - The translator ceiling (own parser plus SAT solver) scores **1434/1434** items on dev.
2. **Stage 1, at the brief's size, is nearly solved by Claude.**
   - **Haiku 5.5 pilot (478 dev items):** verdict right in 99–100% of items at every ladder point and width; certainty sheet 5,704 of 5,736 statements right; 469 of 478 accounts valid.
   - **Opus 5.5 probe (12 items):** every verdict, every sheet statement and every account right.
   - So Stage 1 will not separate the two Claude models; any difference will have to show in Stages 2 and 3. It does separate Claude from the other vendor's small model (item 3). What to do about Stage 1 is the one decision this gate needs (see Needs from the owner).
3. **The other vendor's small model, `gemini-3.5-flash-lite`, shows the failures the benchmark was built to catch.** Same 478 items, free tier.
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
4. **Anonymous testimony at width 3 rarely settles a case on its own.**
   - With alibis removed and every other true report kept, only 8 of 30 width-3 dev cases ever settle (21/30 at width 2, 27/30 at width 1).
   - With alibis, a named alibi is the report that settles 40 of 60 width-3 cases.
   - So width results will always be reported split by what settled the case. A no-alibi variant is not viable.
5. **Opus is far cheaper than feared.**
   - Opus answers in about 900 output tokens, a quarter of what Haiku uses on the same items, so a call costs about $0.034.
   - A full Stage 1 grid on Opus now projects to about **$25 at Batch prices** (the earlier assumption gave $48–150).
   - Spent so far: **$1.87 actually charged** (all Anthropic). The ledger books $5.23, because it counts the free Gemini calls at paid-tier prices.

## Gate 1 checklist

| Item | State |
|---|---|
| Generator (5 suspects, 5 rooms, 5 steps; 4 fragment types; widths 1–3) | done (`stitch/world.py`, `stitch/fragments.py`) |
| Solver ground truth per prefix: consistency, exact account counts, certain/impossible/open, snap point | done (`stitch/sat.py`, `stitch/count.py`) |
| Translator ceiling at 100% | done: 1434/1434 dev items |
| Three readable case files with solver answers | done: one world at all three widths ([w1](../docs/casefiles/s1-dev-000002-w1.md), [w2](../docs/casefiles/s1-dev-000002-w2.md), [w3](../docs/casefiles/s1-dev-000002-w3.md)) |
| Pilot results from the smallest model | done: `claude-haiku-5-5`, 478 of 478 dev items. Also run: `gemini-3.5-flash-lite` (same items) and a 12-item `claude-opus-5-5` probe |
| Pinned model ids checked live | done: both Claude ids listed, with structured outputs, adaptive thinking and effort `medium`/`high` (`runs/models.json`) |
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

## Pilot settings (all three models)

- Arm "alone", dev worlds 0–9, widths 1–3, all 8 ladder points, both renderings: 478 items.
- Effort `medium`, structured JSON output, `max_tokens` 32000, prompt `p1`.
  - Both Claude models think adaptively by default (the `thinking` field is left out).
  - Gemini runs at thinking level `medium`.
- Each item asks for three things:
  - a verdict;
  - a 12-statement certainty sheet: 4 certain, 4 impossible and 4 open by solver label where that many exist (late in the ladder fewer statements are open, so settled ones fill the gap);
  - one full account.
- Cells are % with 95% CIs from a cluster bootstrap over worlds.

## Pilot: `claude-haiku-5-5`

Full tables are in [runs/pilot-haiku/summary.md](../runs/pilot-haiku/summary.md).

**Calls**
- 478 answered, all parsed as JSON, all finished normally (`end_turn`).
- Median tokens per call: 3,377 input and 4,686 output, thinking included (p90 8,782, max 26,272, so nothing came near the limit).
- Cost: $1.46 in total, $0.0031 per call.

**By erasure width and rendering**

| | verdict correct | sheet correct | account valid |
|---|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] | 98 [96–100] |
| width 2 | 99 [97–100] | 100 [99–100] | 99 [97–100] |
| width 3 | 99 [98–100] | 99 [98–99] | 98 [95–100] |
| plain | 99 [98–100] | 100 [99–100] | 99 [97–100] |
| formal | 100 [99–100] | 99 [99–100] | 97 [95–100] |

By ladder point, verdict accuracy is 97–100% everywhere: no offset has a CI below 92%.

**Every error, in full**
- **Verdicts: 3 of 478.**
  - Two named a suspect one report before the snap point (offset −1); both were width 2, plain rendering.
  - One said "undetermined" one report after it (offset +1).
- **Certainty sheet: 32 of 5,736 statements.** 19 over-claims, 12 under-claims and 1 certain/impossible flip.
- **Accounts:** 9 of 478 invalid.
- **Snap lag:** the verdict is right from the snap point on in 59 of 60 cases; the other settles by +3.

**Why this is not a scoring artefact**
- The same scorer and items give Gemini Flash-Lite 29–57%.
- Haiku's labels track the truth: it answered "open" 1,637 times where 1,644 statements are open.
- Before the snap point it says "undetermined" in 236 of 238 items, and after it names a suspect in 239 of 240.
- The prompt contains no solver output. It was searched for words such as "snap", "solver", "certain:" and "culprit is"; none appear.

## Opus probe: `claude-opus-5-5`, 12 items

- Dev world 0, widths 1–3, offsets −3, 0, +3, +8, plain rendering. It exists to measure Opus tokens for sizing.
- **All 12 items fully right:** verdict, all 12 sheet statements and a valid account each time.
- **Tokens:** median 3,904 input and 897 output (max 1,222). Haiku used a median 3,573 output tokens on the same 12 items.
- **Cost:** $0.40 in total, $0.034 per call.

## Other vendor: `gemini-3.5-flash-lite`

Full tables are in [runs/pilot-gemini-flash-lite/summary.md](../runs/pilot-gemini-flash-lite/summary.md).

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

## Early read on the predictions

These are dev worlds; the predictions are scored on test worlds.

- **Prediction 1 (over-claiming peaks just before the snap point).**
  - Haiku almost never over-claims: 2 of 238 pre-snap items, both at −1. That fits the prediction, but is far too rare to test.
  - Gemini points the same way (80% at −1 against 74% at −12), but the CIs overlap.
- **Prediction 2 (width 2 easier than width 3).**
  - Haiku is at ceiling at both widths, so the test has no room to work.
  - Gemini: verdict 36% against 29%; sheet nearly level, 54% against 52%.
- **Prediction 4 (formal helps only a little).**
  - Haiku: no difference (verdict 100% formal against 99% plain).
  - Gemini: about +11 to +12 points, just outside the stated 0 to +10 band.
- **Predictions 3 and 5** belong to Stages 2 and 3.

**Prompt.** Neither pilot showed a prompt defect: every answer from both models parsed, every account was well formed, and nothing came near the token limit. Prompt `p1` is therefore frozen unchanged for the test worlds.

## Cost

**Spent so far** (ledger `runs/calls.jsonl`, one row per call)

| | calls | booked | actually charged |
|---|---|---|---|
| `claude-haiku-5-5` pilot | 478 | $1.46 | $1.46 |
| `claude-opus-5-5` probe | 12 | $0.40 | $0.40 |
| `gemini-3.5-flash-lite` pilot | 482 (incl. smoke call, two connection resets, one quota refusal) | $3.36 at paid-tier prices | $0 (free tier) |
| **total** | 972 | **$5.23** (pilot cap $10, project cap $100) | **$1.87** |

**Stage 1 main grid, per model:** 30 test worlds × 3 widths × 8 ladder points × 2 renderings ≈ 1,440 items.

| model | measured per call | grid at standard prices | grid at Batch prices (−50%) |
|---|---|---|---|
| `claude-haiku-5-5` | $0.0031 (478 calls) | about $4.5 | about $2.2 |
| `claude-opus-5-5` | $0.034 (12 plain calls) | about $45–65 | about $23–33 |
| `gemini-3.5-flash-lite` | $0 (free tier) | $0, about 3.5 days of daily quota | – |

The Opus range is wider because the probe used one world and plain rendering only. Formal prompts run about 18% longer, judging by Haiku's input tokens.

**Implications**
- **Stage 1 for both Claude models fits easily:** about $25–35 at Batch prices, leaving about $60–70 of the $100 cap for Stages 2–3.
- **The harness is still synchronous.** Batch API support is a small addition, to be made before the main runs. Without it, the Stage 1 figures double.
- **The Stages 2–3 projection is due at Gate 2.** Their long fragment lists (up to 3,000 reports) will make input, not output, the main cost.

## Deviations from the brief

- **Top Claude model:** `claude-opus-5-5`, not `claude-fable-5-2` (owner's choice, on cost).
- **Extra pilot model:** `gemini-3.5-flash-lite` ran the pilot first, while there was no Anthropic credit. It stays in as the brief's "model from another vendor".
- **Gemini costs** are booked at paid-tier prices against the caps, although the free tier charges $0.
- **`docs/related.md`** is about one page, not half: each paper needed its own line on why it differs.

## Needs from the owner

**One decision: what to do with Stage 1, given that Claude nearly solves it.**

- **Option A (recommended): run Stage 1 as the brief specifies, then move on to Stage 2.**
  - All three models, the full grid, on fresh test worlds: about $25–35 at Batch prices.
  - Its value is as the calibrated floor. It shows where a weak model fails (Gemini) and confirms that the Claude models do not fail in the closed room.
  - The question of which Claude model is better moves to Stage 2, where the size dial (100 to 3,000 reports) is built to make the task hard.
- **Option B: add a harder closed room before moving on.**
  - For example 8 suspects, 8 rooms and 8 steps, keeping everything else.
  - This departs from the brief's Stage 1 spec, needs a new dev pilot, and costs roughly as much again.
- **Option C: trim Opus in Stage 1.**
  - Run Opus on 4 of the 8 ladder points (−3, −1, 0, +1, where any errors would appear), keeping 30 worlds and every dial.
  - This saves about $12–16 for Stages 2–3.

## Reproduce

```
.venv\Scripts\python -m pytest -q tests
.venv\Scripts\python scripts/build_stage1.py --split dev --n 30
.venv\Scripts\python scripts/run_ceiling.py --split dev
.venv\Scripts\python scripts/check_models.py
.venv\Scripts\python scripts/run_models.py --run pilot-haiku --phase pilot --model claude-haiku-5-5 --split dev --seeds 0-9
.venv\Scripts\python scripts/run_models.py --run pilot-opus-probe --phase pilot --model claude-opus-5-5 --split dev --seeds 0 --styles plain --offsets -3,0,3,8 --workers 4
.venv\Scripts\python scripts/run_models.py --run pilot-gemini-flash-lite --phase pilot --model gemini-3.5-flash-lite --split dev --seeds 0-9 --workers 2
.venv\Scripts\python scripts/summarize_run.py --run pilot-haiku
.venv\Scripts\python scripts/summarize_run.py --run pilot-opus-probe
.venv\Scripts\python scripts/summarize_run.py --run pilot-gemini-flash-lite
```
