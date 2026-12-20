# Run `s2-solver-gemini`

model `gemini-3.5-flash-lite`, effort `medium`, arm `solver`, split `test` worlds 100000-100009, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 46; worlds: 2
- stop reasons: {'STOP': 41, 'MAX_TOKENS': 5}
- JSON parsed: 40/46
- input tokens per call: median 56381, max 402680
- output tokens per call (incl. thinking): median 23152, p90 58990, max 103208
- cost: total $0.0000, per call $0.00000

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -1 | 96 [94–100] | 0 [0–0] | – | – |
| +0 | 43 [33–47] | – | 35 [33–35] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 77 [64–91] | 0 [0–0] | 27 [20–33] | 0 [0–0] |
| width 2 | 67 [67–67] | 0 [0–0] | 33 [33–33] | 0 [0–0] |
| width 3 | 58 [58–58] | 0 [0–0] | 50 [50–50] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -1 | 61 [60–61] | 0 [0–0] | 53 [51–60] | 0 [0–0] |
| +0 | 55 [44–59] | 0 [0–0] | 33 [29–35] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 66 [52–81] | 0 [0–0] | 35 [28–42] | 0 [0–0] |
| width 2 | 50 [50–50] | 0 [0–0] | 50 [50–50] | 0 [0–0] |
| width 3 | 50 [50–50] | 0 [0–0] | 50 [50–50] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 36 [27–45] | 91 [82–100] |
| width 2 | 33 [33–33] | 67 [67–67] |
| width 3 | 25 [25–25] | 83 [83–83] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 83 [80–83] | 80 [80–80] | 61 [60–61] |
| plain | 57 [50–59] | 36 [28–39] | 4 [0–6] |

## Tool use by erasure width

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| width 1 | 95 [91–100] | 23 [18–27] | 36 [27–45] |
| width 2 | 92 [92–92] | 33 [33–33] | 33 [33–33] |
| width 3 | 83 [83–83] | 25 [25–25] | 25 [25–25] |

## Tool use by rendering

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| formal | 91 [89–100] | 48 [40–50] | 61 [60–61] |
| plain | 91 [83–94] | 4 [0–6] | 4 [0–6] |

- turns per item: median 2, max 8; tool calls with input errors: 25
- items with any error: 31; of these, last translation not exact: 31 (prediction 3 counts this share)

## Stage 2 by size

Each world is asked at every size (100, 300, 1,000, 3,000 reports), at N − 1 (not yet settled) and N (settled by report N). The settling report is always the last one, so the N − 1 / N contrast also tests the end of the context (reports/math_notes.md, section 6).

## Everything by size

| group | verdict correct | over-claim at N − 1 | under-claim at N | wrong name at N | sheet correct | account valid |
|---|---|---|---|---|---|---|
| 100 reports | 81 [75–83] | 0 [0–0] | 38 [33–50] | 0 [0–0] | 74 [67–77] | 44 [25–50] |
| 300 reports | 80 [75–82] | 0 [0–0] | 29 [20–50] | 0 [0–0] | 67 [67–67] | 40 [36–50] |
| 1,000 reports | 47 [33–50] | 0 [0–0] | 38 [0–50] | 0 [0–0] | 31 [11–36] | 13 [0–17] |

## Verdict by size and width

| group | verdict correct |
|---|---|
| 100 reports, width 1 | 88 [75–100] |
| 100 reports, width 2 | 75 [75–75] |
| 100 reports, width 3 | 75 [75–75] |
| 300 reports, width 1 | 86 [75–100] |
| 300 reports, width 2 | 75 [75–75] |
| 300 reports, width 3 | 75 [75–75] |
| 1,000 reports, width 1 | 57 [33–75] |
| 1,000 reports, width 2 | 50 [50–50] |
| 1,000 reports, width 3 | 25 [25–25] |

## Verdict by size and rendering

| group | verdict correct |
|---|---|
| 100 reports, plain | 62 [50–67] |
| 100 reports, formal | 100 [100–100] |
| 300 reports, plain | 57 [50–60] |
| 300 reports, formal | 100 [100–100] |
| 1,000 reports, plain | 50 [50–50] |
| 1,000 reports, formal | 43 [0–50] |

## Matched pairs: N − 1 and N both right

Each size asks one case only twice, just before the settling report and at it, so this measures whether the verdict changes correctly, not whether a right answer persists. Pairs with one side missing are counted, not scored.

| group | both right | complete pairs | one side missing |
|---|---|---|---|
| 100 reports | 62 [50–67] (5 of 8) | 8 | 0 |
| 300 reports | 57 [50–60] (4 of 7) | 7 | 1 with only N − 1 |
| 1,000 reports | 14 [0–17] (1 of 7) | 7 | 1 with only N |

## Three intervals by size

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | 100 reports | 81.2 | [75.0–83.3] | [57.0–93.4] | 16 → 16 (-0.172) | 71.1 [31.0–91.7] |
| verdict correct | 300 reports | 80.0 | [75.0–81.8] | [54.8–93.0] | 15 → 15 (-0.187) | 69.0 [31.0–91.7] |
| verdict correct | 1,000 reports | 46.7 | [33.3–50.0] | [24.8–69.9] | 15 → 15 (-0.189) | 47.5 [16.8–78.6] |
| verdict correct | all | 69.6 | [63.6–71.4] | [55.2–80.9] | 46 → 46 (-0.048) | 64.6 [28.9–85.8] |
| all 12 sheet answers right | 100 reports | 56.2 | [50.0–58.3] | [33.2–76.9] | 16 → 16 (-0.182) | 52.5 [21.4–83.2] |
| all 12 sheet answers right | 300 reports | 53.3 | [50.0–54.5] | [30.1–75.2] | 15 → 15 (-0.200) | 52.5 [19.8–81.8] |
| all 12 sheet answers right | 1,000 reports | 13.3 | [0.0–16.7] | [3.7–37.9] | 15 → 15 (-0.111) | 23.1 [3.9–66.8] |
| all 12 sheet answers right | all | 41.3 | [36.4–42.9] | [28.3–55.7] | 46 → 46 (-0.054) | 42.6 [18.2–75.0] |
| account valid | 100 reports | 43.8 | [25.0–50.0] | [23.1–66.8] | 16 → 16 (-0.053) | 42.6 [15.4–76.9] |
| account valid | 300 reports | 40.0 | [36.4–50.0] | [19.8–64.3] | 15 → 15 (-0.158) | 45.0 [15.4–78.6] |
| account valid | 1,000 reports | 13.3 | [0.0–16.7] | [3.7–37.9] | 15 → 15 (-0.111) | 23.1 [3.9–66.8] |
| account valid | all | 32.6 | [27.3–34.3] | [20.9–47.0] | 46 → 46 (-0.052) | 35.4 [14.2–71.1] |
| sheet statements right | 100 reports | 74.5 | [66.7–77.1] | [64.0–82.7] | 192 → 81 (0.014) | – |
| sheet statements right | 300 reports | 66.7 | [66.7–66.7] | [59.5–73.1] | 180 → 180 (-0.014) | – |
| sheet statements right | 1,000 reports | 31.1 | [11.1–36.1] | [13.9–55.7] | 180 → 16 (0.118) | – |
| sheet statements right | all | 57.8 | [51.5–59.8] | [50.0–65.2] | 552 → 160 (0.009) | – |

## Prediction 3 (this run's part)

- with solver, "flat": not judged, sizes run were [100, 300, 1000] (needs all four)
- with solver, "translation errors": 31 of 31 items with any error (100%) have a fullest translation that is not exact (4 made no tool call); holds (needs ≥ 80%)
