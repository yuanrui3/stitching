# Run `s1-gemini-flash-lite`: exploratory Stage 1 measures

model `gemini-3.5-flash-lite`, arm `alone`, split `test`; 1344 items from 29 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

## A. How the case settles (from the case files, no model output)

A case settles by **single** reports if each non-culprit is ruled out by some one report within the first k\* reports; otherwise it needs a **combination** of reports. Amplification = (where single reports alone would settle it) / k\*.

| width | cases | single | combination | mean amplification |
|---|---|---|---|---|
| 1 | 29 | 28 | 1 | 1.02 |
| 2 | 28 | 4 | 24 | 2.21 |
| 3 | 28 | 6 | 22 | 1.73 |

## A1. Verdict after the snap point, by how the case settles

| group | verdict correct | wrong name | under-claim |
|---|---|---|---|
| width 1, single | 59 [50–67] | 34 [27–42] | 7 [3–12] |
| width 1, combination | 50 [50–50] | 50 [50–50] | 0 [0–0] |
| width 2, single | 75 [56–94] | 22 [6–38] | 3 [0–9] |
| width 2, combination | 43 [34–53] | 46 [35–55] | 11 [7–16] |
| width 3, single | 56 [35–75] | 40 [23–58] | 4 [0–8] |
| width 3, combination | 45 [37–53] | 45 [35–55] | 10 [5–15] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 55 [50–61] |
| level 1 | 38 [29–47] |
| level 2 | 0 [0–0] |
| depth 0-1 | 69 [57–79] |
| depth 2-3 | 59 [50–68] |
| depth 4-6 | 46 [35–55] |
| depth 7+ | 46 [30–60] |
| depth none | 38 [28–47] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 70 [67–74] | 23 [20–27] | 7 [5–8] |
| width 1, depth 2-3 | 41 [35–48] | 47 [41–53] | 12 [8–15] |
| width 1, depth 4-6 | 35 [23–48] | 53 [38–68] | 12 [4–21] |
| width 1, depth 7+ | 0 [0–0] | 100 [100–100] | 0 [0–0] |
| width 1, depth none | 25 [16–37] | 68 [57–78] | 7 [2–13] |
| width 2, depth 0-1 | 59 [49–68] | 36 [27–44] | 6 [4–8] |
| width 2, depth 2-3 | 41 [35–46] | 52 [46–59] | 7 [5–9] |
| width 2, depth 4-6 | 38 [33–44] | 54 [49–60] | 8 [5–11] |
| width 2, depth 7+ | 26 [17–35] | 65 [52–77] | 9 [5–15] |
| width 2, depth none | 20 [15–27] | 76 [69–81] | 4 [2–7] |
| width 3, depth 0-1 | 52 [46–58] | 43 [38–50] | 4 [3–6] |
| width 3, depth 2-3 | 25 [19–30] | 69 [62–76] | 7 [5–9] |
| width 3, depth 4-6 | 21 [15–27] | 73 [67–80] | 6 [4–8] |
| width 3, depth 7+ | 13 [6–23] | 85 [74–92] | 2 [1–5] |
| width 3, depth none | 14 [8–18] | 78 [70–89] | 8 [3–12] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 49 [45–52] | 45 [41–49] | 7 [6–8] |
| level 1 | 17 [14–21] | 76 [70–81] | 6 [4–10] |
| level 2 | 15 [0–30] | 78 [67–100] | 8 [0–12] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 70 [62–78] |
| p_max 0.5–0.8 | 78 [73–83] |
| p_max 0.8–1.01 | 90 [83–98] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 222 | 46 | 176 |
| possible, not most likely | 146 | 19 | 127 |
| ruled out | 153 | 1 | 152 |
| all | 521 | 66 | 455 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 15 [10–21] | 8 [4–12] |
| min(p, 1−p) 0.1–0.3 | 17 [14–20] | 8 [6–11] |
| min(p, 1−p) 0.3–0.51 | 22 [19–25] | 12 [10–14] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 36 [26–47] | 55 [40–69] | 19 [10–29] |
| width 2 | 15 [5–26] | 45 [31–60] | 9 [2–19] |
| width 3 | 12 [4–23] | 43 [29–59] | 5 [0–14] |
| all | 21 [16–27] | 48 [39–57] | 11 [6–17] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 58 | 53 | 450 | 298 of 2933 | 46 of 348 |
| 2 | 56 | 55 | 447 | 243 of 2223 | 38 of 386 |
| 3 | 56 | 56 | 447 | 171 of 1668 | 33 of 404 |
| all | 170 | 164 | 1344 | 712 of 6824 | 117 of 1138 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 0.69 [0.66–0.72] | 0.58 [0.53–0.63] | 0.47 [0.41–0.54] | 0.31 [0.28–0.33] |
| width 2 | 0.54 [0.50–0.58] | 0.42 [0.37–0.48] | 0.30 [0.23–0.38] | 0.31 [0.29–0.34] |
| width 3 | 0.48 [0.44–0.51] | 0.39 [0.36–0.43] | 0.31 [0.26–0.35] | 0.30 [0.28–0.32] |
| before snap | 0.58 [0.56–0.61] | 0.49 [0.45–0.52] | 0.39 [0.34–0.43] | 0.34 [0.33–0.35] |
| from snap | 0.55 [0.53–0.57] | 0.44 [0.41–0.47] | 0.33 [0.30–0.37] | 0.27 [0.24–0.30] |
| all | 0.57 [0.55–0.59] | 0.46 [0.44–0.49] | 0.36 [0.33–0.39] | 0.31 [0.29–0.32] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 48.9 | [42.7–55.4] | [42.6–55.2] | 450 → 240 (0.060) | 50.0 [42.6–55.0] |
| verdict correct | width 2 | 32.7 | [27.2–38.7] | [27.1–38.7] | 447 → 248 (0.054) | 33.2 [26.9–40.1] |
| verdict correct | width 3 | 29.1 | [24.6–33.3] | [25.0–33.5] | 447 → 433 (0.002) | 28.9 [25.0–33.2] |
| verdict correct | all | 36.9 | [33.8–40.2] | [33.6–40.4] | 1344 → 765 (0.017) | 37.8 [33.2–40.1] |
| all 12 sheet answers right | width 1 | 21.8 | [15.6–28.5] | [15.8–29.2] | 450 → 144 (0.146) | 23.1 [16.8–31.0] |
| all 12 sheet answers right | width 2 | 5.6 | [2.2–10.7] | [2.5–11.9] | 447 → 100 (0.232) | 6.9 [3.6–14.2] |
| all 12 sheet answers right | width 3 | 2.2 | [0.4–4.5] | [0.9–5.3] | 447 → 202 (0.081) | 3.6 [1.2–10.9] |
| all 12 sheet answers right | all | 9.9 | [7.0–13.2] | [6.8–14.2] | 1344 → 252 (0.095) | 11.9 [8.3–16.8] |
| account valid | width 1 | 40.2 | [34.1–46.9] | [34.0–46.8] | 450 → 221 (0.071) | 40.1 [33.2–47.5] |
| account valid | width 2 | 12.1 | [6.7–19.0] | [7.0–20.0] | 447 → 99 (0.235) | 14.2 [9.1–21.4] |
| account valid | width 3 | 4.5 | [2.2–6.7] | [2.7–7.4] | 447 → 315 (0.028) | 5.2 [2.9–10.0] |
| account valid | all | 19.0 | [16.0–22.4] | [15.7–22.8] | 1344 → 469 (0.041) | 19.8 [16.8–23.1] |
| sheet statements right | width 1 | 68.9 | [65.8–72.2] | [65.3–72.2] | 5400 → 704 (0.036) | – |
| sheet statements right | width 2 | 53.7 | [49.9–58.0] | [49.5–57.9] | 5364 → 545 (0.046) | – |
| sheet statements right | width 3 | 47.8 | [44.4–51.0] | [44.4–51.1] | 5364 → 864 (0.027) | – |
| sheet statements right | all | 56.8 | [54.9–58.8] | [54.5–59.0] | 16128 → 1841 (0.014) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

11158 rows, 5143 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 0.77 [0.56–1.07] |
| width 3 | 0.43 [0.32–0.59] |
| depth 2–3 | 0.34 [0.27–0.43] |
| depth 4–6 | 0.30 [0.23–0.40] |
| depth 7+ | 0.16 [0.10–0.26] |
| not derivable by unit propagation | 0.14 [0.10–0.21] |
| formal rendering | 1.90 [1.65–2.18] |
| before the snap point | 0.93 [0.79–1.10] |

### G2. Verdict correct after the snap point

673 rows, 346 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 1.25 [0.64–2.47] |
| width 3 | 1.12 [0.57–2.21] |
| settles by combination | 0.50 [0.26–0.95] |
| culprit at level ≥ 1 | 0.55 [0.33–0.93] |
| formal rendering | 1.77 [1.30–2.39] |
| offset > 0 | 1.17 [0.79–1.72] |

### G3. Verdict over-claim before the snap point

671 rows, 521 positive.

| term | odds ratio [95% CI] |
|---|---|
| p_max (per 0.1) | 1.14 [1.00–1.29] |
| width 2 | 2.87 [1.67–4.95] |
| width 3 | 5.00 [2.80–8.91] |
| formal rendering | 0.61 [0.45–0.82] |
