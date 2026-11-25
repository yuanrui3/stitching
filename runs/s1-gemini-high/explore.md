# Run `s1-gemini-high`: exploratory Stage 1 measures

model `gemini-3.5-flash-lite`, arm `alone`, split `test`; 221 items from 10 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

## A. How the case settles (from the case files, no model output)

A case settles by **single** reports if each non-culprit is ruled out by some one report within the first k\* reports; otherwise it needs a **combination** of reports. Amplification = (where single reports alone would settle it) / k\*.

| width | cases | single | combination | mean amplification |
|---|---|---|---|---|
| 1 | 10 | 10 | 0 | 1.00 |
| 2 | 10 | 1 | 9 | 2.23 |
| 3 | 9 | 3 | 6 | 1.73 |

## A1. Verdict after the snap point, by how the case settles

| group | verdict correct | wrong name | under-claim |
|---|---|---|---|
| width 1, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, combination | 91 [74–100] | 0 [0–0] | 9 [0–26] |
| width 3, single | 92 [75–100] | 0 [0–0] | 8 [0–25] |
| width 3, combination | 87 [70–100] | 13 [0–30] | 0 [0–0] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 95 [89–99] |
| level 1 | 88 [62–100] |
| depth 0-1 | 100 [100–100] |
| depth 2-3 | 98 [92–100] |
| depth 4-6 | 100 [100–100] |
| depth 7+ | 76 [50–95] |
| depth none | 88 [62–100] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth none | 94 [83–100] | 6 [0–17] | 0 [0–0] |
| width 2, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 2-3 | 96 [91–99] | 4 [1–9] | 0 [0–0] |
| width 2, depth 4-6 | 94 [86–99] | 6 [1–14] | 0 [0–0] |
| width 2, depth 7+ | 71 [60–90] | 29 [10–40] | 0 [0–0] |
| width 2, depth none | 75 [48–98] | 22 [2–46] | 2 [0–6] |
| width 3, depth 0-1 | 97 [93–100] | 3 [0–7] | 0 [0–0] |
| width 3, depth 2-3 | 85 [73–93] | 14 [6–24] | 2 [0–6] |
| width 3, depth 4-6 | 75 [64–85] | 23 [14–34] | 2 [0–6] |
| width 3, depth 7+ | 59 [55–66] | 39 [32–41] | 2 [0–4] |
| width 3, depth none | 56 [22–88] | 44 [12–78] | 0 [0–0] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 93 [91–96] | 6 [4–8] | 0 [0–1] |
| level 1 | 78 [56–95] | 21 [5–40] | 1 [0–4] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 36 [8–62] |
| p_max 0.5–0.8 | 23 [14–33] |
| p_max 0.8–1.01 | 70 [62–100] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 20 | 15 | 5 |
| possible, not most likely | 11 | 8 | 3 |
| ruled out | 1 | 0 | 1 |
| all | 32 | 23 | 9 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 16 [6–36] | 14 [6–33] |
| min(p, 1−p) 0.1–0.3 | 14 [7–22] | 13 [6–20] |
| min(p, 1−p) 0.3–0.51 | 22 [14–32] | 15 [10–21] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 95 [85–100] | 100 [100–100] | 95 [85–100] |
| width 2 | 61 [33–89] | 94 [83–100] | 61 [33–89] |
| width 3 | 56 [28–83] | 83 [67–94] | 56 [28–83] |
| all | 71 [57–86] | 93 [85–98] | 71 [57–86] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 20 | 3 | 78 | 0 of 692 | 0 of 41 |
| 2 | 19 | 5 | 73 | 1 of 654 | 0 of 48 |
| 3 | 18 | 10 | 70 | 0 of 535 | 1 of 49 |
| all | 57 | 18 | 221 | 1 of 1881 | 1 of 138 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 0.97 [0.95–0.99] | 0.94 [0.91–0.97] | 0.91 [0.86–0.96] | 0.29 [0.24–0.33] |
| width 2 | 0.90 [0.85–0.95] | 0.84 [0.75–0.92] | 0.77 [0.66–0.89] | 0.28 [0.21–0.32] |
| width 3 | 0.81 [0.73–0.89] | 0.72 [0.60–0.85] | 0.64 [0.46–0.82] | 0.33 [0.33–0.34] |
| before snap | 0.89 [0.85–0.92] | 0.83 [0.76–0.89] | 0.76 [0.68–0.86] | 0.33 [0.31–0.34] |
| from snap | 0.90 [0.87–0.93] | 0.85 [0.80–0.90] | 0.79 [0.72–0.87] | 0.27 [0.21–0.32] |
| all | 0.90 [0.86–0.93] | 0.84 [0.78–0.89] | 0.78 [0.70–0.86] | 0.30 [0.26–0.33] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 96.2 | [92.5–100.0] | [89.3–98.7] | 78 → 78 (-0.034) | 93.1 [76.9–98.0] |
| verdict correct | width 2 | 76.7 | [61.6–91.2] | [58.0–88.7] | 73 → 27 (0.275) | 73.1 [52.5–87.0] |
| verdict correct | width 3 | 72.9 | [60.6–85.5] | [57.8–84.0] | 70 → 41 (0.101) | 71.1 [55.0–84.6] |
| verdict correct | all | 82.4 | [75.0–89.5] | [73.8–88.6] | 221 → 101 (0.057) | 80.2 [69.0–88.1] |
| all 12 sheet answers right | width 1 | 79.5 | [67.5–90.8] | [65.2–88.9] | 78 → 42 (0.123) | 76.9 [59.9–88.1] |
| all 12 sheet answers right | width 2 | 43.8 | [21.9–65.8] | [25.1–64.5] | 73 → 21 (0.404) | 45.0 [25.0–64.6] |
| all 12 sheet answers right | width 3 | 25.7 | [8.6–44.9] | [11.8–47.2] | 70 → 21 (0.349) | 26.9 [11.9–47.5] |
| all 12 sheet answers right | all | 50.7 | [39.5–62.3] | [39.4–61.9] | 221 → 72 (0.099) | 50.0 [37.8–64.6] |
| account valid | width 1 | 97.4 | [93.8–100.0] | [91.1–99.3] | 78 → 78 (-0.019) | 93.7 [76.9–98.7] |
| account valid | width 2 | 84.9 | [77.5–91.8] | [75.0–91.4] | 73 → 73 (-0.027) | 83.2 [69.0–90.9] |
| account valid | width 3 | 70.0 | [52.8–87.3] | [50.4–84.3] | 70 → 25 (0.267) | 69.0 [50.0–84.6] |
| account valid | all | 84.6 | [77.1–91.6] | [75.7–90.7] | 221 → 88 (0.071) | 83.2 [71.1–90.0] |
| sheet statements right | width 1 | 97.0 | [95.3–98.8] | [94.5–98.4] | 936 → 324 (0.020) | – |
| sheet statements right | width 2 | 89.8 | [84.7–94.9] | [83.6–93.9] | 876 → 136 (0.063) | – |
| sheet statements right | width 3 | 80.8 | [72.7–89.2] | [70.6–88.1] | 840 → 76 (0.109) | – |
| sheet statements right | all | 89.5 | [86.4–92.7] | [85.7–92.4] | 2652 → 328 (0.027) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

1859 rows, 1727 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 0.07 [0.01–0.62] |
| width 3 | 0.02 [0.00–0.12] |
| depth 2–3 | 0.12 [0.03–0.45] |
| depth 4–6 | 0.07 [0.03–0.18] |
| depth 7+ | 0.02 [0.01–0.09] |
| not derivable by unit propagation | 0.02 [0.00–0.09] |
| formal rendering | 0.38 [0.18–0.80] |
| before the snap point | 0.73 [0.47–1.12] |

### G2. Verdict correct after the snap point

Not fitted: 103 of 110 outcomes are positive.

### G3. Verdict over-claim before the snap point

111 rows, 32 positive.

| term | odds ratio [95% CI] |
|---|---|
| p_max (per 0.1) | 1.18 [0.68–2.03] |
| width 2 | 7.89 [1.52–41.06] |
| width 3 | 9.80 [5.55–17.28] |
| formal rendering | 0.57 [0.32–1.00] |
