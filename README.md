# Stitching (拼图)

A benchmark for one skill: recovering what happened from many small, partly
anonymised fragments, and knowing how much of it is actually settled.

A small world is hidden. The reader sees only witness fragments; a description
that fits w suspects is a w-literal clause. A SAT solver gives exact ground
truth for every prefix of the fragment list:

- whether the fragments are consistent;
- how many accounts remain;
- which statements are certain, impossible or open;
- the **snap point**: the first prefix at which the culprit is unique.

Status: Gate 1 is done (generator, solver ground truth, translator ceiling, pilots on
Claude Haiku 5.5, Gemini Flash-Lite and a 12-item Opus probe); see `reports/gate1.md`. See `LOG.md` for decisions and
`docs/related.md` for related work.

## Layout

```
stitch/world.py      hidden worlds (5 suspects, 5 rooms, 5 steps)
stitch/fragments.py  fragment types, compilation to clauses, true-fragment pools
stitch/sat.py        CNF encoding, incremental SAT ground truth, snap point
stitch/count.py      exact account counting (DP over suspects), independent of the CNF
stitch/render.py     plain and formal renderings
stitch/tasks.py      certainty-sheet sampling, prompt text, answer schema
stitch/parse.py      parser for rendered prompts (translator ceiling)
stitch/ceiling.py    translator ceiling: parse -> solve -> answer
stitch/score.py      mechanical scoring
stitch/llm.py        model calls, cost ledger, spending caps
stitch/stats.py      cluster bootstrap over worlds, snap lag; Wilson, Beta-Binomial, clustered logit
stitch/labels.py     exploratory difficulty labels (proof level, propagation depth, posteriors)
stitch/explore.py    exploratory scores (cost-matrix sheet, coherence, matched pairs)
stitch/liar_labels.py  Stage 3 witness conflicts (minimal conflicting sets, blame, routes)
stitch/solver_tool3.py DRAFT compact solve-tool format (not used by any run; Gate 2)
scripts/             one command per artefact
runs/                model answers, scores, summaries; calls.jsonl is the cost ledger
docs/casefiles/      readable case files with solver answers
```

## Commands

```
python -m venv .venv && .venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m pytest -q tests
.venv\Scripts\python scripts/build_stage1.py --split dev --n 30
.venv\Scripts\python scripts/run_ceiling.py --split dev
.venv\Scripts\python scripts/show_case.py data/stage1/dev/s1-dev-000002-w2.json

# model runs (need ANTHROPIC_API_KEY in the environment; every call goes to runs/calls.jsonl)
.venv\Scripts\python scripts/check_models.py
.venv\Scripts\python scripts/run_models.py --run pilot-haiku --phase pilot --model claude-haiku-5-5 --split dev --seeds 0-9
.venv\Scripts\python scripts/run_models.py --run pilot-opus-probe --phase pilot --model claude-opus-5-5 --split dev --seeds 0 --styles plain --offsets -3,0,3,8
.venv\Scripts\python scripts/summarize_run.py --run pilot-haiku
# Gemini (needs GEMINI_API_KEY; free tier, resumable after a daily-quota stop)
.venv\Scripts\python scripts/run_models.py --run pilot-gemini-flash-lite --phase pilot --model gemini-3.5-flash-lite --split dev --seeds 0-9 --workers 2
.venv\Scripts\python scripts/summarize_run.py --run pilot-gemini-flash-lite
# same pipeline with a fake client (no key, no spend): add --dry-run to run_models and summarize_run

# Stage 1 report (pre-registered predictions 1, 2, 4; draft until all runs are in)
.venv\Scripts\python scripts/stage1_report.py

# cost projection and translation losses (CPU only)
.venv\Scripts\python scripts/project_costs.py        # reports/cost_projection.md
.venv\Scripts\python scripts/translation_drops.py    # reports/translation_drops.md
.venv\Scripts\python scripts/sheet_difficulty.py     # reports/sheet_difficulty.md

# exploratory, CPU only (not pre-registered): labels, extra scores, intervals, models
.venv\Scripts\python scripts/explore_stage1.py --run s1-haiku
.venv\Scripts\python scripts/math_checks.py      # numbers in reports/math_notes.md
.venv\Scripts\python scripts/stage3_baselines.py # reports/stage3_baselines.md
# Gate 2 changes (2026-12-18)
.venv\Scripts\python scripts/harden_stage3_sheets.py --split test   # decision 4 on built Stage 3 files
.venv\Scripts\python scripts/probe_schema.py --spend-cap 3.60 --cap-runs s2-schema-probe,s2-haiku-dev,s2-haiku,s3-haiku-dev,s3-haiku
.venv\Scripts\python scripts/run_models.py --run s2-haiku --phase stage2 --stage 2 --model claude-haiku-5-5 --split test --seeds 100000-100009 --styles plain --sizes 100,300,1000 --batch --spend-cap 3.60 --cap-runs s2-schema-probe,s2-haiku-dev,s2-haiku,s3-haiku-dev,s3-haiku
.venv\Scripts\python scripts/summarize_run.py --run s2-haiku
# Gemini on a no-billing project: add --gemini-free-tier; Stage 2 solver arm: --arm solver --tool solver3
```

Spending caps ($10 pilot, $100 project) are enforced in `stitch/llm.py` before each call.
Predictions are fixed in `PLAN.md`.

Synthetic worlds only. CPU only. API keys are read from the environment and never written to disk.

## Licence

MIT; see `LICENSE`.
