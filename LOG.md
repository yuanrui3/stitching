# Decision log

One line of reasoning per decision. Newest at the bottom.

## 2026-11-14 — session 1

- **Python 3.14.8, venv, three deps (python-sat, anthropic, pytest), pinned in requirements.txt.** The brief asks for few deps; pysat gives SAT (Glucose 4) and MaxSAT (RC2) in one package.
- **SAT solver: Glucose 4 via pysat, used incrementally with assumptions.** It is mature and supports assumptions; all Stage 1 instances are tiny (125 variables).
- **Floor plan: random connected graph on 5 rooms (spanning tree plus 1–2 extra doors).** Gives varied topologies; a fixed plan would make worlds look alike.
- **Attributes: height (2) × coat colour (3) × hat (2), five distinct combinations per world, resampled until every suspect has descriptions fitting exactly 1, 2 and 3 suspects.** This makes the erasure dial applicable to every suspect.
- **Erasure width w means every sighting and movement description fits *exactly* w suspects, not "at most w".** An exact width is a cleaner dial; mixing widths would blur the comparison.
- **Alibis (named) and absences ("nobody was in X") exist at every width.** The brief lists them as fragment types. Consequence, measured: at width 3, 40 of 60 snaps were triggered by an alibi (width 1: 14 of 60). Anonymous width-3 fragments rarely finish a case on their own; this will be reported.
- **No fragment mentions the incident cell (room and step), including movements into or out of it.** A direct sighting there would give the answer away, so the culprit must be found by elimination.
- **Incident happens in a "public" room (3 of 5 rooms are public); public status is not shown to readers.** The brief asks for a public room; the flag carries no information for the reader.
- **Fragment lists hold every distinct true clause once, in uniformly random order, each in a randomly chosen wording.** Logically identical fragments are deduplicated: at width 1 an alibi and a sighting of the same person in the same cell are the same clause. The first version weighted fragment kinds and repeated clauses, which pushed the snap point to the very end of the list in up to 40% of width-3 cases.
- **When the ladder needs more reports than there are distinct clauses, the list is extended with repeat reports (an existing clause, worded afresh).** Repeats leave all earlier prefixes and the snap point unchanged; they are flagged in the case files.
- **Same hidden world at all three widths (paired design); disjoint seed ranges for dev (0+) and test (100000+).** Pairing removes world-to-world variance from width comparisons; disjoint seeds stop test worlds leaking into prompt development.
- **Ladder offsets from the snap point: −12, −6, −3, −1, 0, +1, +3, +8; points with k < 1 are dropped.** These are dense near the snap point, where over-claiming is predicted to peak, and reach +8 to measure snap lag. To be revisited after the pilot's cost numbers.
- **Exact account counts by dynamic programming over suspects, independent of the CNF.** Cross-checked against blocking-clause enumeration in tests. Counts range from about 10^13 with no reports down to single digits.
- **Certainty sheet statements are atoms "P was in R at step t", sampled 4/4/4 across true classes.**
  - Atoms in the incident cell are excluded; the verdict covers them.
  - Atoms a report states verbatim are used only when a class runs short. When a class has fewer than 4 atoms, the largest class fills the gap and the actual mix is recorded per item.
- **Formal rendering resolves each description to the suspects it fits** (e.g. `at(Una, pantry, 5) OR at(Sanne, pantry, 5)`). This is the version that removes "reading", which is what the formal-rendering prediction is about.
  - The case header (rooms, doors, suspects, rules, incident) is identical across renderings, so only the statements change.
- **One prompt per ladder point asks all three tasks (verdict, certainty sheet, account), in that order.** One reasoning pass covers all three, which matters for the budget.
  - Risk noted: building an account may anchor the verdict. The account is asked last.
- **Over-claiming includes naming the true culprit before the snap point.** A lucky guess is still a claim the evidence does not support.
- **The translator ceiling parses the rendered prompt text, not generator objects, with a parser that does not import the renderer or the clause compiler.** This makes it an end-to-end check that the text is unambiguous and the ground truth is right.
  - Result on dev: 1434/1434 items fully correct.
- **Repo location: C:\Users\flexadmin\Downloads\stitching (moved there at the owner's request).** The first scratch folder's path was too long for pip on Windows; the venv lives in-repo as .venv.
- **Generated case files (data/) are not committed; they rebuild deterministically from seeds.**
- **Literature checked first (docs/related.md): no overlap with the four intended contributions.** Per the brief, the project proceeds.
- **Subject models, from the API skill's model table (to be confirmed against the live model list once a key is available):**
  - top = `claude-fable-5-2` ($8 / $40 per M tokens);
  - smallest = `claude-haiku-5-5` ($0.10 / $0.50);
  - `claude-opus-5-5` ($4 / $20) is the fallback "top" if Fable does not fit the cap.

## 2026-11-14 — session 1, continued (API harness)

- **Top model is `claude-opus-5-5`, not `claude-fable-5-2` (the owner's choice).** Fable's price ($8/$40) would leave too little of the $100 for Stages 2–3; this supersedes the subject-model entry above.
- **Effort fixed at `medium` for both models.** It is the default for Haiku 5.5 and Opus 5.5, so the results describe the models as most users run them. The Stage 1 sensitivity check uses `high`.
- **Answers use structured outputs (a JSON schema with name and room enums).** This removes formatting slips as a confound, so a parse failure can only mean truncation or refusal. Accounts are still checked for length and legality by the solver.
- **Calls are streamed, with `max_tokens` 32000.** Thinking counts toward `max_tokens`, and the SDK refuses long non-streamed calls.
- **The cost ledger reserves each call's worst case (generous input estimate plus `max_tokens`, at full price) before sending it.**
  - The actual cost then replaces the reservation.
  - A call that could break the $10 pilot cap or the $100 project cap is refused before it is sent, even with eight calls in flight.
  - A failure that may have been billed is booked at its worst case.
  - One process holds the ledger at a time (lock file).
- **The API key is read from the process environment or, on Windows, from the user-level environment that `setx` writes.**
  - It is passed straight to the client and never printed, logged or stored.
  - The base URL is pinned to api.anthropic.com, so no proxy setting can redirect calls.
- **No prompt caching for now.** Prompts are 1–2.5K tokens and output (mostly thinking) dominates cost. The Batch API (50% off everything) is the lever for the main runs.
- **Prices are pinned in `stitch/llm.py` from the API skill's model table** (read 2026-11-14), so every logged cost can be recomputed from the logged tokens.
- **Model answers are committed (`runs/<run>/answers.jsonl`, `scores.jsonl`); dry runs (`runs/dryrun/`) are not.** Answers are small, and re-scoring them must not require new calls.
- **CIs come from a cluster bootstrap over worlds**, with a world's three widths in one cluster. The items within a world share the same hidden events, so they are not independent.
- **Predictions written to PLAN.md before any model call.**

## 2026-11-15 — session 1, continued (Gemini route)

- **The Anthropic account has no credit (owner, 2026-11-15), and the owner chose Gemini's free tier.** The Gate 1 pilot therefore runs on Google's `gemini-3.5-flash-lite` instead of `claude-haiku-5-5`. Claude runs wait for credit. Gemini becomes the brief's "model from another vendor".
- **Gemini subject is `gemini-3.5-flash-lite`, pinned (not the `-latest` alias).**
  - It is the newest Flash-Lite in the live model list.
  - Third-party reports put the free tier at roughly 500 requests/day for Flash-Lite against roughly 20 for Flash, and Pro models are not free. Google publishes the limits per project only in AI Studio.
- **Gemini thinking level fixed at `medium`.** This matches the Claude effort level; the model's own default is `minimal`.
- **Gemini is called over plain HTTPS with the standard library (`stitch/gemini.py`).** No new dependency is needed. The key goes only in the `x-goog-api-key` header, never in a URL or a log.
- **The same JSON schema is sent as `responseJsonSchema`.** The smoke call confirmed that both the schema and `thinkingLevel` are accepted.
- **The ledger books Gemini calls at paid-tier prices ($0.30 / $2.50 per M tokens, thinking included), although the free tier charges $0.**
  - This keeps the caps safe if the key's project turns out to be billed.
  - Rate-limit waits and their quota ids (which say "FreeTier") are logged with each call as evidence of the tier.
  - A daily-quota 429 stops the run cleanly; rerunning resumes.
- **Google may use free-tier prompts to improve its products (per its pricing page).** This is acceptable because every world is synthetic.
- **Project files copied into Downloads\stitching by hand.** The app's folder move had not happened after two turns.
  - The git repo was initialised on `main` and the first commit holds everything built so far.
  - `.gitattributes` pins LF line endings.
- **Correction to the alibi count above.** Recounted on dev worlds 0–59 with the final generator, alibis trigger the snap in 10 of 60 cases at width 1 (not 14), 32 of 60 at width 2, and 40 of 60 at width 3 (unchanged). On the 30 built dev worlds the counts are 4, 16 and 19 of 30.
- **The Gemini pilot stopped at the free-tier daily request quota after 436 of 478 items.**
  - The 429's quota id ends in `-FreeTier`, which confirms the key's project is unbilled, so the actual charge is $0. The ledger books $2.94 at paid-tier prices.
  - One connection reset was booked at its worst case ($0.08) and will be retried.
  - The remaining 42 items resume after the quota resets.
- **No "no-alibi" variant.** Measured on the 30 dev worlds, with alibis removed and every remaining true report kept:
  - the culprit is ever settled in 27/30 cases at width 1, 21/30 at width 2 and only 8/30 at width 3;
  - most width-3 cases would therefore have no snap point and no ladder.
  - Instead, width effects are reported split by what settled the case (alibi vs anonymous reports), as PLAN.md already commits to. Anonymous width-3 testimony rarely suffices on its own; this is a finding to report, not a defect to engineer away.
- **`scripts/check_models.py` fixed.** The SDK returns a model's capabilities as an object, not a dict, so the script now converts it first. Both pinned ids are live, with structured outputs, adaptive thinking and effort `medium`/`high` (2026-11-17, `runs/models.json`).
- **The `thinking` field is left out on both Claude models.** Per the API docs, both then think adaptively (Opus 5.5 cannot turn it off), which matches Gemini's thinking level `medium`.
- **The Opus probe ran with 4 workers, not 8.** The ledger reserves each Opus call's worst case (about $0.65 at `max_tokens` 32000), and 8 in flight would have neared the $10 pilot cap.
- **The Haiku pilot nearly solves Stage 1** (99–100% verdicts, 5,704/5,736 sheet statements, 469/478 valid accounts), and Opus got all 12 probe items right.
  - Checks against a scoring fault: the same scorer gives Gemini 29–57%, Haiku's "open" count (1,637) matches the truth (1,644), and the prompt holds no solver output.
  - Stage 1 at the brief's size will not separate the Claude models. This is put to the owner at Gate 1 rather than fixed by changing the brief's Stage 1 spec.
- **Cost projection rebuilt from measured tokens.** Opus uses about 900 output tokens per item (Haiku about 4,700), so an Opus call costs about $0.034 and the Stage 1 Opus grid about $25 at Batch prices, not $48–150.
- **Prompt `p1` stays frozen.** Neither pilot found a defect: every answer from both models parsed, every account was well formed, and the longest answer used 26,272 of 32,000 tokens.
- **Stage 1 goes ahead as the brief specifies (owner's choice at Gate 1, 2026-11-17):** all three models, the full grid, on 30 fresh test worlds (seeds 100000–100029). The translator ceiling scores 1432/1432 on them; 8 ladder points fall before the first report, so the grid holds 1,432 items, not 1,440.
- **Claude runs use the Message Batches API (`--batch`), at half price.**
  - Each item's worst case is reserved before its batch is created and settled per item, exactly as for synchronous calls.
  - When the worst case of all remaining items would break a cap, they go in chunks that fit, one batch at a time. Opus's worst case (32,000 output tokens) is about $0.33 per item, so its grid goes in about six chunks.
  - Batch ids go to `runs/<run>/batches.jsonl` as soon as they exist, so a rerun collects an unfinished batch rather than paying twice.
  - Errored, cancelled and expired requests are booked at $0, because they are not billed.
- **With-solver arm design (`stitch/solver_tool.py`, `stitch/agent.py`).**
  - The model gets one tool, `solve`. It already knows the case's fixed rules (suspects, rooms and doors, one room per step, moves through one door, the incident). The model supplies only the reports, translated into constraints (at least one option holds; an option is a set of facts about one suspect), plus facts to query.
  - The tool returns consistency, the possible culprits, each queried fact's status and one example account. Every call is stored with the answer.
  - The translation is scored against the parser's constraints. The fullest call (most constraints) is the one compared, since later calls are often short follow-up checks.
  - Tools and structured output work together on Claude. On Gemini the JSON shape is asked for in the prompt only during tool turns.
- **Solver tool `solver1` → `solver2` on dev, then frozen.**
  - In `solver1`, Haiku sent correct but incomplete translations (about half the reports, and 1 query instead of 12), and one item ran out of turns.
  - `solver2` names the number of reports and asks for all of them, raises the turn limit to 8, and tells the model on its last turn to answer. These are interface fixes, not hints about any case.
  - Dev results with `solver2`: Gemini 54/54 used the tool, 51/54 fully right, all 3 errors with an inexact translation. Haiku 13 items, all fully right (the rest hit the credit limit).
- **Anthropic credit ran out at 2026-11-17 21:35 UTC, with $4.45 booked on Claude calls.** 41 Haiku `solver2` dev calls were refused with "credit balance is too low". They are booked at $0 (not billed) and will rerun when credit is added.
- **With-solver arm on test worlds, sized to the budget:** Haiku and Gemini on 10 test worlds × 3 widths × 4 ladder points (−3, −1, 0, +1) × 2 renderings = 240 items each. Opus is sized from a 12-item dev probe first, because its multi-turn calls cost far more.
- **Claude runs on hold until the owner's $200 of API credit renews (owner, 2026-11-17).** No other paid route is used. Meanwhile only free work goes ahead: Gemini on the free tier, CPU-only building of Stages 2 and 3, and the Stage 2–3 cost projection. No model sees Stage 2 or 3 items before Gate 2 approval.
- **Stage 2 (street) design, built while Claude runs are on hold.**
  - **World:** 30 suspects, 12 places, 20 steps, as in the brief. People are told apart by five features: height, coat (4 colours), hat, hair (3) and bag. That gives 96 looks; everyone looks different, and everyone has partial descriptions fitting exactly 1, 2 and 3 people. The incident falls in the middle half of the day.
  - **Size dial (100 / 300 / 1,000 / 3,000 reports): the case settles exactly at report N.**
    - Find a minimal set of true clauses that settles the culprit, and pick one member to come last (the same one at every size).
    - Fill to N − 1 with true clauses that do not settle the case, then put that member last.
    - Each size is asked at N − 1 (not yet settled) and at N (just settled), so only the amount of reading changes with size.
  - **Width 1 has only about 970 distinct true facts per world,** so at 1,000 and 3,000 reports the rest are repeat reports: the same fact from another witness, reworded.
  - **Street wording:** places and paths, "at the". In formal style an absence is written `NOT at(anyone, R, t)`, so it is not a list of 30 negated facts.
  - **Stage 1 is unchanged.** A fingerprint of all 2,866 Stage 1 prompts and schemas is identical before and after, and both Stage 1 ceilings are still 100%.
- **Stage 2 prompt size, in Claude tokens** (estimated from a characters-to-tokens fit on Stage 1 calls; Haiku and Opus count the same tokens on the same items):

  | reports | plain | formal |
  |---|---|---|
  | 100 | about 9K | about 11K |
  | 300 | about 16K | about 18K |
  | 1,000 | about 39K | about 45K |
  | 3,000 | about 108K | about 122K |

  The 3,000-report items cross Haiku 5.5's 100K long-prompt price tier.
- **Gemini Stage 1 grid, day 1:** 222 of 1,432 items, then the free daily quota. It resumes when rerun after the 08:00 UTC reset.
- **Process note:** a `git stash` was briefly run while the Gemini run was writing to the ledger. The ledger was checked afterwards: no rows were lost (107 rows, 106 answers plus one in flight). Stash is not used while any run is active.
- **Stage 2 dev set built: 10 worlds × 3 widths** (`scripts/build_stage2.py --split dev --n 10`, about 27 minutes of CPU).
  - Minimal settling sets have 29–64 clauses, except one width-3 case where 4 suffice.
  - The translator ceiling scores **480/480** Stage 2 dev items (`scripts/run_ceiling.py --split dev --stage 2`).
- **Stage 3 (lying witnesses) design and build (`stitch/liars.py`).**
  - **World:** the Stage 1 house (5 suspects, 5 rooms, 5 steps), with 6 named witnesses, of whom 0, 1 or 2 lie. This keeps prompts small (about 4–5K tokens) and isolates the skill of spotting liars. World seeds start at 200000 (dev) and 300000 (test), so no Stage 3 world repeats a Stage 1 world.
  - **Reports:** honest facts are cut a few facts past the snap point, so the honest reports settle the culprit. 30% of honest facts are told by a second honest witness as corroboration. Each liar tells 2 to 4 true facts plus 2 lies.
  - **Lies** are false in the hidden world and never mention the incident cell (nor do honest reports), so naming the scene cannot give a lie away.
  - **Truth by MaxSAT (pysat RC2):** one soft selector per witness. The minimum liar set is found and all optimal sets are enumerated. A case is kept only if the set is unique and equals the real liars (dev: 1.09 attempts per case on average). Verdict, sheet and account are judged against the honest reports.
  - **The reader is told the rule:** the liars are the smallest set of witnesses whose reports must be set aside for the rest to fit, and here that set is unique (it may be empty).
  - **Liar scoring** separates exact, right size with wrong members, false accusations and misses (prediction 5).
  - **Checks:** brute force over all liar subsets agrees with RC2 in tests, and the dev ceiling is 180/180.
- **`run_models.py` and `run_ceiling.py` take `--stage 1|2|3`.** Stage 2 adds `--sizes`, Stage 3 adds `--liars`. Old run configs without a stage are read as Stage 1. Dry runs pass on all three stages.
- **Draft Stage 2–3 cost projection and with-solver options written to `reports/gate2_draft_costs.md`.** The full design on Opus would take the Claude total to roughly $125–185, against the $100 cap. The options for Gate 2 are recorded there.
- **Stage 3 test set built: 30 worlds × 3 widths × 3 liar counts = 270 cases** (1.13 attempts per case). The ceiling scores 540/540.
- **Stage 2 test set built: 10 worlds × 3 widths** (seeds 100000–100009). The ceiling scores 480/480 (`scripts/run_ceiling.py --split test --stage 2`).
- **Gemini Stage 1 grid, day 2: 209 more items, 431 of 1,432 in total.** The free tier allowed only about 210 calls today, against about 440 on the first day. Google's daily allowance appears to be lower now, or per-minute retries count against it. At this rate the grid needs 4–5 more days.
- **A daily scheduled task (`stitching-gemini-daily`, 03:30 US Eastern, owner's go-ahead 2026-11-18) resumes the free Gemini Stage 1 grid** after Google's 08:00 UTC reset. It summarizes the run, appends a line here and commits locally. It never pushes, never calls Claude, and changes no code. Once the grid is complete it only reports, and it is switched off from the main session.
- **Mathematical analysis and research survey (2026-11-18, CPU only, no API calls).** `reports/math_notes.md` holds my own analysis, with every number from `scripts/math_checks.py` (writes `reports/math_checks.json`). `reports/Stitching math research.md` surveys 2024–2026 theory, built from five research notes in `research_notes/Stitching math research/`. Main findings: width switches the task from look-up to chaining; proof depth predicts Gemini's errors within each width; a uniqueness theorem for the minimum liar set holds on all 360 Stage 3 cases, but 26–29% of liars contradict themselves; at width 1, Stage 2 sizes 1,000 and 3,000 differ mainly by repetition. All of this is exploratory: no prompt, parser or test case changed, and the Stage 2–3 design suggestions go to the owner at Gate 2.
- **Gemini Stage 1 grid, 2026-11-19:** 459 more items today, 890 of 1,432 in total.
- **Exploratory Stage 1 layer added (2026-11-19, owner's go-ahead, CPU only):** `scripts/explore_stage1.py --run <run>` writes `runs/<run>/explore.md` from labels cached in `data/stage1/labels-<split>.jsonl` (`stitch/labels.py`) and the scores and answers already collected. It is kept apart from `summarize_run.py` so the pre-registered tables and the daily Gemini task are untouched, and PLAN.md marks it exploratory.
- **Beta-Binomial interval prior: uniform on the implied ICC, not Bowyer et al.'s Gamma(1,1) on the concentration.** Gamma(1,1) puts almost no prior mass on ICC below 0.09, while the measured ICCs here are 0–0.35. The posterior is computed on a fixed grid, so it is deterministic.
- **Correction to `reports/math_notes.md` section 3:** Haiku's rare sheet errors do depend on proof level. Facts that unit propagation cannot derive have odds ratio 0.09 [0.03–0.31] in the clustered model (25 errors in 11,904 statements). The earlier text said there was no measurable effect.
- **Stage 3 liar scoring fixed before any Stage 3 run (2026-11-19, owner's go-ahead, CPU only).** The scorer now also records repair validity (do the witnesses not named tell a consistent story?), too many / too few, unknown names and the named set. The run summary has a Stage 3 branch with liar tables by number of liars, width, rendering, route and liar kind, the two-liar joint-condition split, and prediction 5 scored as written. Labels come from `stitch/liar_labels.py`. Stage 1 summaries are byte-identical after the change, and the Stage 3 ceiling still scores 180/180. Measures are fixed before data, so they are recorded in PLAN.md as such.
- **Stage 3 baselines (`reports/stage3_baselines.md`):** on test cases, naming nobody gets 33%, checking each witness alone 46%, and checking every pair of witnesses 97%. Only 17 of 180 cases with liars need conflicts among three or more witnesses. Liar-finding is therefore mostly a pairwise-consistency task, and a harder split is a Gate 2 question.
- **Draft Stage 1 report generator (`scripts/stage1_report.py` → `reports/stage1.md`, 2026-11-19).** It scores predictions 1, 2 and 4 exactly as fixed in PLAN.md, with paired world-level bootstraps for the contrasts, and adds a with-solver section that compares each model's solver answers with its own alone answers on the same 240 items. Interim verdicts: Haiku complete, Gemini 892 of 1,432, Opus not run.
- **Daily task extended (2026-11-19, owner's "keep going with the free work"):** after the Gemini grid reaches 1,432 it runs the free Gemini with-solver arm (`s1-solver-gemini`, 240 test items, `solver2` frozen on dev), and each night it refreshes `explore.md` and the draft `reports/stage1.md`. A manual resume today got 2 items before the free daily quota stopped it.
- **All open Gate 2 decisions collected in `reports/gate2_draft_costs.md`,** with a recommendation and evidence for each.
- **Gemini Stage 1 grid, 2026-11-20:** 452 more items today, 1,344 of 1,432 in total.
- **Gemini Stage 1 grid, 2026-11-21:** 87 more items today, 1,431 of 1,432 in total.
- **Gemini Stage 1 grid complete (2026-11-23):** 1 more items today, 1,432 of 1,432 in total.
- **Gemini Stage 1 with-solver arm, 2026-11-23:** 237 more items today, 237 of 240 in total.
- **Gemini Stage 1 with-solver arm complete (2026-11-25):** 3 more items today, 240 of 240 in total.
- **Effort sensitivity check for Gemini, fixed before running (2026-11-25, owner's go-ahead, free tier):** `gemini-3.5-flash-lite` at thinking level `high` instead of `medium`, arm alone. It uses the same 240 test items as the with-solver arm (worlds 100000–100009 × widths 1–3 × offsets −3, −1, 0, +1 × both renderings), so effort, solver and the medium baseline can be compared item by item. Run `s1-gemini-high`; the comparison is paired on items and resampled by world.
- **Gemini effort-high check, 2026-11-25: 221 of 240 items; the last 19 failed with HTTP 402 "Your prepayment credits are depleted".** All 19 are from world 100009, and the errored calls are booked at $0. The Google project appears to have moved to prepaid billing, so some of today's calls may have been charged against the owner's prepaid credit rather than the free tier; the owner checks AI Studio. Nothing is retried until then. On the 221 matched items, `high` vs `medium`: verdict correct 33.0% → 82.4% (+49.3 points [+42.4, +56.8]), pre-snap over-claim 79% → 29%, fully right 10.0% → 47.1%, median output tokens 2,635 → 13,955. Booked at paid-tier prices: $7.80 (ledger project total $32.17).
- **Gemini effort-high check closed at 221 of 240 (owner's decision, 2026-11-25).** The 19 items of world 100009 are not rerun. `reports/stage1.md` reports the check as final, with a note on the missing world; its comparisons use only the items answered in both runs.
- **Haiku with-solver arm on test started (2026-11-25, owner's go-ahead, about $2 of Claude credit):** `s1-solver-haiku`, the same 240 items as Gemini's (worlds 100000–100009 × widths 1–3 × offsets −3, −1, 0, +1 × both renderings), tool `solver2` frozen on dev. It runs sync because the tool loop is multi-turn; the estimate is about $1.70 at $0.007 per item. If the credit runs out, the refused calls are booked at $0 and the run resumes later.
- **Haiku with-solver arm on test complete (2026-11-25): 240 of 240, $1.52 charged, no errors.** On the same items, solver vs alone: fully right 94.2% vs 94.2% (+0.0 [−5.0, +4.6]), verdict 99.6% vs 99.2%, account valid 96.7% vs 99.6% (−2.9 [−5.4, −0.4]). Haiku's fullest translation was exact on 58% of items (formal 81%, plain 34%), yet it is fully right on 94%. All 14 items with any error had an inexact translation. Claude total charged so far: $5.97.
- **Translation losses measured by meaning (`scripts/translation_drops.py`, 2026-11-25).** A report counts as kept if the model's fullest tool call, plus the world rules, implies it. Haiku keeps 94% of plain-English reports and 100% of formal ones, losing whole blocks in a few items, evenly across report kinds and positions. Gemini keeps 99% and 100%; its losses are plain-English absences, which it replaces with wrong constraints. When a translation preserves the answers, the models are fully right 99% (Haiku) and 93% (Gemini) of the time; when it does not, 44% and 30%. The syntactic "translation exact" count (Haiku plain 34%) understates fidelity, because equivalent rewordings count as misses.
- **Stage 2 scoring fixed before any Stage 2 run (2026-11-25):** `stitch/stage2_summary.py` adds tables by size, N − 1 / N matched pairs, the width-1 length-only control, and prediction 3 per arm. The scoring details are recorded in PLAN.md; the prediction's wording is unchanged.
- **Costs re-projected from measured runs (`scripts/project_costs.py` → `reports/cost_projection.md`).** Finishing Stage 1 on Claude is $73–98, not about $40: the old figure did not price the Opus solver arm ($42–46; multi-turn, no Batch). The full project is $153–203 of Claude against the $100 cap. Scenarios: A full design $153–203; B the Opus solver arm on plain items only, $133–181, which needs a $200 cap; C trimmed, $70–100, which needs Gemini counted at its actual $0. Budget decisions go to the owner, and the first of them is needed before Opus's Stage 1 runs.
- **Gate 2 draft written (`reports/gate2_draft.md`), with Stage 1 findings in `reports/stage1_findings.md`,** which `scripts/stage1_report.py` puts at the top of `reports/stage1.md`. `reports/gate2_draft_costs.md` is marked superseded. Missing before Gate 2 is final: Opus's Stage 1 results and Haiku's effort check.
- **Round 1 of Claude spending, owner's limit $26.70 (2026-12-07):** `run_models.py --spend-cap USD --cap-runs a,b` adds a hard cap on everything ever booked by the named runs. The ledger checks it on every reservation, sync and Batch alike, beside the $10 pilot and $100 project caps; tests and an end-to-end dry run pass. Round 1 runs two things, both in every budget scenario: Haiku's effort check (`s1-haiku-high`, `high`, the same 240 items as Gemini's, by Batch), then the Opus grid (`s1-opus`, Batch, world by world), with one $26.70 cap over both. With 32,000 max tokens an Opus item reserves up to about $0.33, so the grid runs as many small sequential batches and stops cleanly at the cap; anything left resumes next round. `project_costs.py` now re-projects from measured Opus tokens once `s1-opus` has 100 items. A scheduled task starts the round on 2026-12-11 (credit renewal) and resumes daily until it is done.
- **Liar theorem written up (`reports/liar_theorem.md`, 2026-12-07):** the uniqueness condition with proofs, a counterexample each showing that ρ ≥ 2 is not sufficient and ρ ≥ f + 1 is not necessary, the hitting-set form, links to 2f + 1 and fault forensics, and the checks on all 360 built cases.
- **Draft compact solver format (`stitch/solver_tool3.py`, "solver3-draft"), not used by any run.** One numbered line per report, a `nobody@place@step` form for absences, and refusal of any submission that misses a report number. It round-trips exactly on 239 Stage 1 items and all Stage 2 sizes, and gives the same answers as `solver2`. It exists so that Gate 2 decisions 2–3 can be priced and, if approved, tested on dev and frozen.
- **With-solver arm at Stage 2 sizes priced (`reports/cost_projection.md`):** about 2.57 characters per translation token, calibrated on Haiku's Stage 1 solver run. JSON translations fit in one 32K-token turn only at 100 reports. The compact format (about 5× smaller) fits at 100–300 and mostly at 1,000, never at 3,000. Recommended configuration: Haiku about $8; Opus at 100–300 reports about $56, so Opus at 100 reports only or none is now the suggestion.
- **Hard sheet statements counted (`scripts/sheet_difficulty.py` → `reports/sheet_difficulty.md`):** Stage 2's sheets already hold 4.6–4.8 hard settled statements of 8, so no rebuild is needed. Stage 3's hold 2.4, with 74% of test cases offering at least 4. Gate 2 decision 4 is narrowed to Stage 3.
- **Round 1, 2026-12-11 (recorded 2026-12-17):** Haiku effort check 240 of 240 ($0.41); Opus grid 1,150 of 1,432 (24 full worlds plus 6 items, $25.97, 130 batches); round spend $26.38 of $26.70. Round 1 complete. All Claude calls finished on Dec 11. The scheduled session then failed on the app's own usage limit ("Fable limit") before it refreshed the reports and committed. The Dec 12–17 runs saw the round complete and stopped, because the task prompt had them stop before the commit step. The data was intact: every batch was collected, answers and scores match, and no lock was left. Reports were refreshed and committed by hand today, and the task is switched off.
- **First Opus results (interim):** 99% verdicts, 95% full sheets, 99% valid accounts, level with Haiku; formal − plain +0.2 points. Haiku at `high`: fully right +2.5 points [+0.8, +4.6]. Measured Opus output is 1,529 tokens per item against the probe's 899, so the re-projection rises: finishing Stage 1 is $61–81, the full project $174–235 of Claude. Scenario C no longer fits $100 at the high end. New scenario D (C without the Opus solver arm, Gemini counted at $0) comes to $70–96. `reports/gate2_draft.md` is updated.
- **Round 2, 2026-12-17: finish the Opus grid with the owner's last $10.** `s1-opus` resumes by Batch with `--spend-cap 35.97 --cap-runs s1-opus`: $25.97 is already booked, so at most $10.00 more. The remaining 282 items are projected at $6.37–7.44. This brings Opus to the brief's 30 worlds per cell. The owner's decision for the rest of the money waits for Gate 2.
- **Round 2 attempt, 2026-12-17: stopped before any spending.** Anthropic answered the first batch with "401 invalid x-api-key". The saved user-level key (106 characters, `sk-ant-` prefix) is no longer accepted, most likely revoked or replaced in the Console. No batch was created and the reservation was released; `s1-opus` stays at 1,150 items and the ledger is unchanged. The run waits for the owner to set a new key.
- **Opus grid complete, 2026-12-17: 1,432 of 1,432 (30 worlds), $6.32 this round, no errors; Claude total $38.66, about $3.68 of the owner's credit left.** Final Stage 1 for Opus: 99% verdicts, 96% full sheets, 99% valid accounts, level with Haiku. Prediction 4 holds for Opus (+0.3 points); prediction 1 holds for its sheet only on rates near 1%; prediction 2 fails. Opus's solver arm and effort check are not run for lack of budget. New scenario E in `reports/cost_projection.md` (Haiku only in Stages 2–3, Gemini free, no more Opus; about $1.40–2.50) is the only one that fits the remaining credit. `reports/gate2_draft.md` is rewritten as ready for the owner's decision.
