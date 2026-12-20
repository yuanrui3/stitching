# Run `s2-haiku`

model `claude-haiku-5-5`, effort `medium`, arm `alone`, split `test` worlds 100000-100009, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 180; worlds: 10
- stop reasons: {'end_turn': 133, 'max_tokens': 47}
- JSON parsed: 132/180
- input tokens per call: median 11269, max 37817
- output tokens per call (incl. thinking): median 10119, p90 32000, max 32000
- cost: total $0.8377, per call $0.00465

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -1 | 71 [66–77] | 1 [0–3] | – | – |
| +0 | 2 [0–6] | – | 68 [62–73] | 4 [0–9] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 37 [30–45] | 0 [0–0] | 63 [57–67] | 0 [0–0] |
| width 2 | 32 [28–33] | 3 [0–10] | 73 [67–83] | 3 [0–10] |
| width 3 | 42 [37–47] | 0 [0–0] | 67 [53–80] | 10 [3–20] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -1 | 27 [25–30] | 0 [0–0] | 68 [64–72] | 0 [0–0] |
| +0 | 31 [28–35] | 0 [0–0] | 64 [58–70] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 28 [22–36] | 0 [0–0] | 59 [55–63] | 0 [0–0] |
| width 2 | 28 [25–31] | 0 [0–0] | 65 [61–70] | 0 [0–0] |
| width 3 | 31 [28–34] | 0 [0–0] | 73 [66–82] | 0 [0–1] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 0 [0–0] | 48 [38–57] |
| width 2 | 0 [0–0] | 53 [42–65] |
| width 3 | 0 [0–0] | 60 [48–73] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| plain | 37 [33–41] | 29 [27–32] | 0 [0–0] |

## Stage 2 by size

Each world is asked at every size (100, 300, 1,000, 3,000 reports), at N − 1 (not yet settled) and N (settled by report N). The settling report is always the last one, so the N − 1 / N contrast also tests the end of the context (reports/math_notes.md, section 6).

## Everything by size

| group | verdict correct | over-claim at N − 1 | under-claim at N | wrong name at N | sheet correct | account valid |
|---|---|---|---|---|---|---|
| 100 reports | 12 [3–22] | 0 [0–0] | 23 [10–37] | 0 [0–0] | 12 [6–19] | 0 [0–0] |
| 300 reports | 48 [43–53] | 3 [0–10] | 83 [67–97] | 10 [0–23] | 39 [37–41] | 0 [0–0] |
| 1,000 reports | 50 [50–50] | 0 [0–0] | 97 [90–100] | 3 [0–10] | 37 [34–41] | 0 [0–0] |

## Verdict by size and width

| group | verdict correct |
|---|---|
| 100 reports, width 1 | 10 [0–30] |
| 100 reports, width 2 | 0 [0–0] |
| 100 reports, width 3 | 25 [10–40] |
| 300 reports, width 1 | 50 [35–65] |
| 300 reports, width 2 | 45 [35–50] |
| 300 reports, width 3 | 50 [50–50] |
| 1,000 reports, width 1 | 50 [50–50] |
| 1,000 reports, width 2 | 50 [50–50] |
| 1,000 reports, width 3 | 50 [50–50] |

## Verdict by size and rendering

| group | verdict correct |
|---|---|
| 100 reports, plain | 12 [3–22] |
| 300 reports, plain | 48 [43–53] |
| 1,000 reports, plain | 50 [50–50] |

## Matched pairs: N − 1 and N both right

Each size asks one case only twice, just before the settling report and at it, so this measures whether the verdict changes correctly, not whether a right answer persists. Pairs with one side missing are counted, not scored.

| group | both right | complete pairs | one side missing |
|---|---|---|---|
| 100 reports | 3 [0–10] (1 of 30) | 30 | 0 |
| 300 reports | 3 [0–10] (1 of 30) | 30 | 0 |
| 1,000 reports | 0 [0–0] (0 of 30) | 30 | 0 |

## Three intervals by size

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | 100 reports | 11.7 | [3.3–21.7] | [5.1–24.7] | 60 → 42 (0.084) | 15.4 [5.7–31.0] |
| verdict correct | 300 reports | 48.3 | [43.3–53.3] | [36.2–60.7] | 60 → 60 (-0.157) | 47.5 [35.4–62.2] |
| verdict correct | 1,000 reports | 50.0 | [50.0–50.0] | [37.7–62.3] | 60 → 60 (-0.200) | 50.0 [37.8–62.2] |
| verdict correct | all | 36.7 | [33.3–40.6] | [30.0–43.9] | 180 → 180 (-0.043) | 37.8 [28.9–45.0] |
| all 12 sheet answers right | 100 reports | 1.7 | [0.0–5.0] | [0.3–8.9] | 60 → 60 (0.000) | 5.7 [0.7–23.1] |
| all 12 sheet answers right | 300 reports | 0.0 | [0.0–0.0] | [0.0–6.0] | 60 → 60 (0.000) | 3.2 [0.1–19.8] |
| all 12 sheet answers right | 1,000 reports | 0.0 | [0.0–0.0] | [0.0–6.0] | 60 → 60 (0.000) | 3.2 [0.1–19.8] |
| all 12 sheet answers right | all | 0.6 | [0.0–1.7] | [0.1–3.1] | 180 → 180 (-0.000) | 4.3 [0.4–21.4] |
| account valid | 100 reports | 0.0 | [0.0–0.0] | [0.0–6.0] | 60 → 60 (0.000) | 3.2 [0.1–19.8] |
| account valid | 300 reports | 0.0 | [0.0–0.0] | [0.0–6.0] | 60 → 60 (0.000) | 3.2 [0.1–19.8] |
| account valid | 1,000 reports | 0.0 | [0.0–0.0] | [0.0–6.0] | 60 → 60 (0.000) | 3.2 [0.1–19.8] |
| account valid | all | 0.0 | [0.0–0.0] | [0.0–2.1] | 180 → 180 (0.000) | 2.7 [0.1–19.8] |
| sheet statements right | 100 reports | 11.5 | [6.0–19.2] | [6.2–20.3] | 720 → 80 (0.113) | – |
| sheet statements right | 300 reports | 38.9 | [37.1–41.0] | [35.4–42.5] | 720 → 720 (-0.010) | – |
| sheet statements right | 1,000 reports | 37.2 | [34.0–40.8] | [33.8–40.8] | 720 → 720 (-0.000) | – |
| sheet statements right | all | 29.2 | [26.9–31.9] | [26.6–32.0] | 2160 → 1080 (0.005) | – |

## Prediction 3 (this run's part)

- alone, "degrades": not judged, sizes run were [100, 300, 1000] (needs 100 and 3,000)
