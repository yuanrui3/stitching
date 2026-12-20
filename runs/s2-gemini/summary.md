# Run `s2-gemini`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `test` worlds 100000-100009, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 480; worlds: 10
- stop reasons: {'STOP': 480}
- JSON parsed: 476/480
- input tokens per call: median 17973, max 141983
- output tokens per call (incl. thinking): median 7578, p90 12486, max 25623
- cost: total $0.0000, per call $0.00000

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -1 | 48 [42–55] | 52 [45–58] | – | – |
| +0 | 20 [13–26] | – | 39 [32–45] | 40 [33–47] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 42 [36–48] | 55 [42–66] | 40 [28–51] | 18 [10–26] |
| width 2 | 27 [22–31] | 52 [41–65] | 35 [24–46] | 59 [49–68] |
| width 3 | 33 [28–38] | 48 [40–56] | 42 [32–52] | 42 [31–55] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -1 | 42 [41–44] | 1 [1–2] | 85 [83–88] | 0 [0–1] |
| +0 | 40 [39–42] | 1 [1–2] | 84 [82–87] | 0 [0–1] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 54 [53–56] | 1 [0–2] | 64 [60–66] | 0 [0–1] |
| width 2 | 35 [34–36] | 2 [1–3] | 95 [93–97] | 0 [0–1] |
| width 3 | 35 [34–36] | 2 [0–3] | 95 [94–97] | 0 [0–1] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 0 [0–0] | 92 [86–97] |
| width 2 | 0 [0–0] | 92 [88–96] |
| width 3 | 0 [0–0] | 95 [91–98] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 29 [25–33] | 46 [45–48] | 0 [0–0] |
| plain | 39 [33–45] | 37 [36–37] | 0 [0–0] |

## Stage 2 by size

Each world is asked at every size (100, 300, 1,000, 3,000 reports), at N − 1 (not yet settled) and N (settled by report N). The settling report is always the last one, so the N − 1 / N contrast also tests the end of the context (reports/math_notes.md, section 6).

## Everything by size

| group | verdict correct | over-claim at N − 1 | under-claim at N | wrong name at N | sheet correct | account valid |
|---|---|---|---|---|---|---|
| 100 reports | 30 [24–34] | 52 [38–67] | 43 [32–55] | 45 [35–55] | 43 [41–45] | 0 [0–0] |
| 300 reports | 37 [31–42] | 45 [37–53] | 37 [23–50] | 43 [33–53] | 42 [40–43] | 0 [0–0] |
| 1,000 reports | 38 [31–44] | 53 [43–63] | 37 [25–48] | 30 [20–45] | 40 [38–42] | 0 [0–0] |
| 3,000 reports | 32 [25–39] | 57 [43–70] | 40 [30–50] | 40 [33–47] | 41 [39–43] | 0 [0–0] |

## Verdict by size and width

| group | verdict correct |
|---|---|
| 100 reports, width 1 | 35 [28–42] |
| 100 reports, width 2 | 22 [12–32] |
| 100 reports, width 3 | 32 [20–45] |
| 300 reports, width 1 | 40 [22–57] |
| 300 reports, width 2 | 35 [28–42] |
| 300 reports, width 3 | 35 [28–42] |
| 1,000 reports, width 1 | 48 [40–55] |
| 1,000 reports, width 2 | 32 [20–45] |
| 1,000 reports, width 3 | 32 [22–42] |
| 3,000 reports, width 1 | 45 [30–60] |
| 3,000 reports, width 2 | 18 [8–28] |
| 3,000 reports, width 3 | 32 [20–45] |

## Verdict by size and rendering

| group | verdict correct |
|---|---|
| 100 reports, plain | 32 [22–40] |
| 100 reports, formal | 28 [22–37] |
| 300 reports, plain | 42 [35–47] |
| 300 reports, formal | 32 [22–42] |
| 1,000 reports, plain | 43 [32–55] |
| 1,000 reports, formal | 32 [22–42] |
| 3,000 reports, plain | 38 [33–43] |
| 3,000 reports, formal | 25 [15–35] |

## Matched pairs: N − 1 and N both right

Each size asks one case only twice, just before the settling report and at it, so this measures whether the verdict changes correctly, not whether a right answer persists. Pairs with one side missing are counted, not scored.

| group | both right | complete pairs | one side missing |
|---|---|---|---|
| 100 reports | 3 [0–10] (2 of 60) | 60 | 0 |
| 300 reports | 7 [2–15] (4 of 60) | 60 | 0 |
| 1,000 reports | 8 [3–13] (5 of 60) | 60 | 0 |
| 3,000 reports | 8 [3–13] (5 of 60) | 60 | 0 |

## Width 1: length alone (3,000 − 1,000 reports)

At width 1 a world has only about 970 distinct true facts, so the 1,000- and 3,000-report haystacks hold the same facts and differ mainly by repetition. Paired by world.

- verdict correct: -2.5 points [-17.5 to +10.0]; all 12 sheet answers right: -15.0 points [-25.0 to -5.0]

## Three intervals by size

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | 100 reports | 30.0 | [24.2–34.2] | [22.5–38.7] | 120 → 120 (-0.049) | 31.0 [21.4–40.1] |
| verdict correct | 300 reports | 36.7 | [30.8–42.5] | [28.6–45.6] | 120 → 120 (-0.046) | 37.8 [26.9–47.5] |
| verdict correct | 1,000 reports | 37.5 | [30.8–44.2] | [29.4–46.4] | 120 → 120 (-0.032) | 37.8 [28.9–50.0] |
| verdict correct | 3,000 reports | 31.7 | [25.0–39.2] | [24.0–40.4] | 120 → 120 (-0.015) | 33.2 [23.1–42.6] |
| verdict correct | all | 34.0 | [31.5–36.7] | [29.9–38.3] | 480 → 480 (-0.012) | 33.2 [28.9–40.1] |
| all 12 sheet answers right | 100 reports | 1.7 | [0.0–5.0] | [0.3–8.9] | 120 → 60 (0.091) | 5.2 [0.7–23.1] |
| all 12 sheet answers right | 300 reports | 1.7 | [0.0–4.2] | [0.5–5.9] | 120 → 120 (-0.009) | 5.2 [1.0–21.4] |
| all 12 sheet answers right | 1,000 reports | 6.7 | [4.2–10.0] | [3.4–12.6] | 120 → 120 (-0.042) | 8.3 [3.9–18.2] |
| all 12 sheet answers right | 3,000 reports | 1.7 | [0.0–4.2] | [0.5–5.9] | 120 → 120 (-0.009) | 5.2 [1.0–21.4] |
| all 12 sheet answers right | all | 2.9 | [1.7–4.4] | [1.7–4.8] | 480 → 475 (0.000) | 3.6 [1.8–10.0] |
| account valid | 100 reports | 0.0 | [0.0–0.0] | [0.0–3.1] | 120 → 120 (0.000) | 2.9 [0.1–19.8] |
| account valid | 300 reports | 0.0 | [0.0–0.0] | [0.0–3.1] | 120 → 120 (0.000) | 2.9 [0.1–19.8] |
| account valid | 1,000 reports | 0.0 | [0.0–0.0] | [0.0–3.1] | 120 → 120 (0.000) | 2.9 [0.1–19.8] |
| account valid | 3,000 reports | 0.0 | [0.0–0.0] | [0.0–3.1] | 120 → 120 (0.000) | 2.9 [0.1–19.8] |
| account valid | all | 0.0 | [0.0–0.0] | [0.0–0.8] | 480 → 480 (0.000) | 2.7 [0.1–18.2] |
| sheet statements right | 100 reports | 42.8 | [41.0–44.9] | [40.3–45.4] | 1440 → 1440 (-0.002) | – |
| sheet statements right | 300 reports | 41.7 | [40.3–43.1] | [39.2–44.3] | 1440 → 1440 (-0.005) | – |
| sheet statements right | 1,000 reports | 40.3 | [38.4–42.2] | [37.8–42.9] | 1440 → 1440 (-0.002) | – |
| sheet statements right | 3,000 reports | 40.8 | [39.0–42.7] | [38.3–43.3] | 1440 → 1440 (-0.003) | – |
| sheet statements right | all | 41.4 | [40.6–42.3] | [40.2–42.7] | 5760 → 5760 (-0.001) | – |

## Prediction 3 (this run's part)

- alone, "degrades": verdict accuracy at 100 minus at 3,000 = -1.7 points [-11.7 to +7.5]; does not hold (needs the CI above 0)
