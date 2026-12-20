# Run `s2-gemini-dev-free`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `dev` worlds 0, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 24; worlds: 1
- stop reasons: {'STOP': 24}
- JSON parsed: 24/24
- input tokens per call: median 18060, max 88944
- output tokens per call (incl. thinking): median 7644, p90 11435, max 17158
- cost: total $0.0000, per call $0.00000

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -1 | 50 [50–50] | 50 [50–50] | – | – |
| +0 | 0 [0–0] | – | 42 [42–42] | 58 [58–58] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 25 [25–25] | 50 [50–50] | 50 [50–50] | 50 [50–50] |
| width 2 | 25 [25–25] | 50 [50–50] | 25 [25–25] | 75 [75–75] |
| width 3 | 25 [25–25] | 50 [50–50] | 50 [50–50] | 50 [50–50] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -1 | 41 [41–41] | 0 [0–0] | 89 [89–89] | 0 [0–0] |
| +0 | 31 [31–31] | 0 [0–0] | 95 [95–95] | 1 [1–1] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 39 [39–39] | 0 [0–0] | 87 [87–87] | 0 [0–0] |
| width 2 | 39 [39–39] | 0 [0–0] | 91 [91–91] | 2 [2–2] |
| width 3 | 30 [30–30] | 0 [0–0] | 99 [99–99] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 0 [0–0] | 100 [100–100] |
| width 2 | 0 [0–0] | 62 [62–62] |
| width 3 | 0 [0–0] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| plain | 25 [25–25] | 36 [36–36] | 0 [0–0] |

## Stage 2 by size

Each world is asked at every size (100, 300, 1,000, 3,000 reports), at N − 1 (not yet settled) and N (settled by report N). The settling report is always the last one, so the N − 1 / N contrast also tests the end of the context (reports/math_notes.md, section 6).

## Everything by size

| group | verdict correct | over-claim at N − 1 | under-claim at N | wrong name at N | sheet correct | account valid |
|---|---|---|---|---|---|---|
| 100 reports | 33 [33–33] | 33 [33–33] | 33 [33–33] | 67 [67–67] | 39 [39–39] | 0 [0–0] |
| 300 reports | 33 [33–33] | 33 [33–33] | 67 [67–67] | 33 [33–33] | 33 [33–33] | 0 [0–0] |
| 1,000 reports | 0 [0–0] | 100 [100–100] | 33 [33–33] | 67 [67–67] | 40 [40–40] | 0 [0–0] |
| 3,000 reports | 33 [33–33] | 33 [33–33] | 33 [33–33] | 67 [67–67] | 31 [31–31] | 0 [0–0] |

## Verdict by size and width

| group | verdict correct |
|---|---|
| 100 reports, width 1 | 0 [0–0] |
| 100 reports, width 2 | 50 [50–50] |
| 100 reports, width 3 | 50 [50–50] |
| 300 reports, width 1 | 50 [50–50] |
| 300 reports, width 2 | 50 [50–50] |
| 300 reports, width 3 | 0 [0–0] |
| 1,000 reports, width 1 | 0 [0–0] |
| 1,000 reports, width 2 | 0 [0–0] |
| 1,000 reports, width 3 | 0 [0–0] |
| 3,000 reports, width 1 | 50 [50–50] |
| 3,000 reports, width 2 | 0 [0–0] |
| 3,000 reports, width 3 | 50 [50–50] |

## Verdict by size and rendering

| group | verdict correct |
|---|---|
| 100 reports, plain | 33 [33–33] |
| 300 reports, plain | 33 [33–33] |
| 1,000 reports, plain | 0 [0–0] |
| 3,000 reports, plain | 33 [33–33] |

## Matched pairs: N − 1 and N both right

Each size asks one case only twice, just before the settling report and at it, so this measures whether the verdict changes correctly, not whether a right answer persists. Pairs with one side missing are counted, not scored.

| group | both right | complete pairs | one side missing |
|---|---|---|---|
| 100 reports | 0 [0–0] (0 of 3) | 3 | 0 |
| 300 reports | 0 [0–0] (0 of 3) | 3 | 0 |
| 1,000 reports | 0 [0–0] (0 of 3) | 3 | 0 |
| 3,000 reports | 0 [0–0] (0 of 3) | 3 | 0 |

## Width 1: length alone (3,000 − 1,000 reports)

At width 1 a world has only about 970 distinct true facts, so the 1,000- and 3,000-report haystacks hold the same facts and differ mainly by repetition. Paired by world.

- verdict correct: +50.0 points [+50.0 to +50.0]; all 12 sheet answers right: +0.0 points [+0.0 to +0.0]

## Three intervals by size

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | 100 reports | 33.3 | [33.3–33.3] | [9.7–70.0] | 6 → 6 (0.000) | 42.6 [8.3–85.8] |
| verdict correct | 300 reports | 33.3 | [33.3–33.3] | [9.7–70.0] | 6 → 6 (0.000) | 42.6 [8.3–85.8] |
| verdict correct | 1,000 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| verdict correct | 3,000 reports | 33.3 | [33.3–33.3] | [9.7–70.0] | 6 → 6 (0.000) | 42.6 [8.3–85.8] |
| verdict correct | all | 25.0 | [25.0–25.0] | [12.0–44.9] | 24 → 24 (0.000) | 35.4 [7.6–83.2] |
| all 12 sheet answers right | 100 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| all 12 sheet answers right | 300 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| all 12 sheet answers right | 1,000 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| all 12 sheet answers right | 3,000 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| all 12 sheet answers right | all | 0.0 | [0.0–0.0] | [0.0–13.8] | 24 → 24 (0.000) | 18.2 [0.6–76.9] |
| account valid | 100 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| account valid | 300 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| account valid | 1,000 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| account valid | 3,000 reports | 0.0 | [0.0–0.0] | [0.0–39.0] | 6 → 6 (0.000) | 21.4 [0.8–76.9] |
| account valid | all | 0.0 | [0.0–0.0] | [0.0–13.8] | 24 → 24 (0.000) | 18.2 [0.6–76.9] |
| sheet statements right | 100 reports | 38.9 | [38.9–38.9] | [28.5–50.4] | 72 → 72 (0.000) | – |
| sheet statements right | 300 reports | 33.3 | [33.3–33.3] | [23.5–44.8] | 72 → 72 (0.000) | – |
| sheet statements right | 1,000 reports | 40.3 | [40.3–40.3] | [29.7–51.8] | 72 → 72 (0.000) | – |
| sheet statements right | 3,000 reports | 30.6 | [30.6–30.6] | [21.1–42.0] | 72 → 72 (0.000) | – |
| sheet statements right | all | 35.8 | [35.8–35.8] | [30.4–41.5] | 288 → 288 (0.000) | – |

## Prediction 3 (this run's part)

- alone, "degrades": verdict accuracy at 100 minus at 3,000 = +0.0 points [+0.0 to +0.0]; does not hold (needs the CI above 0)
