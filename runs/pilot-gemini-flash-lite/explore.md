# Run `pilot-gemini-flash-lite`: exploratory Stage 1 measures

model `gemini-3.5-flash-lite`, arm `alone`, split `dev`; 478 items from 10 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

## A. How the case settles (from the case files, no model output)

A case settles by **single** reports if each non-culprit is ruled out by some one report within the first k\* reports; otherwise it needs a **combination** of reports. Amplification = (where single reports alone would settle it) / k\*.

| width | cases | single | combination | mean amplification |
|---|---|---|---|---|
| 1 | 10 | 10 | 0 | 1.00 |
| 2 | 10 | 2 | 8 | 2.46 |
| 3 | 10 | 3 | 7 | 1.67 |

## A1. Verdict after the snap point, by how the case settles

| group | verdict correct | wrong name | under-claim |
|---|---|---|---|
| width 1, single | 72 [56–86] | 21 [10–34] | 6 [1–11] |
| width 2, single | 50 [25–75] | 38 [12–62] | 12 [12–12] |
| width 2, combination | 44 [27–59] | 36 [25–48] | 20 [6–38] |
| width 3, single | 88 [88–88] | 12 [12–12] | 0 [0–0] |
| width 3, combination | 25 [16–36] | 66 [57–75] | 9 [4–16] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 60 [48–71] |
| level 1 | 40 [32–45] |
| depth 0-1 | 80 [64–88] |
| depth 2-3 | 56 [33–83] |
| depth 4-6 | 42 [25–75] |
| depth 7+ | 50 [17–67] |
| depth none | 40 [32–45] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 70 [61–78] | 26 [18–35] | 4 [3–6] |
| width 1, depth 2-3 | 45 [32–56] | 50 [40–64] | 4 [2–7] |
| width 1, depth 4-6 | 17 [0–33] | 75 [56–100] | 8 [0–19] |
| width 1, depth none | 36 [22–54] | 58 [43–70] | 6 [0–11] |
| width 2, depth 0-1 | 58 [43–69] | 39 [28–54] | 3 [1–4] |
| width 2, depth 2-3 | 36 [27–46] | 59 [49–70] | 4 [2–6] |
| width 2, depth 4-6 | 35 [30–41] | 62 [57–68] | 3 [1–6] |
| width 2, depth 7+ | 27 [23–33] | 66 [60–73] | 7 [0–12] |
| width 2, depth none | 23 [8–31] | 68 [58–85] | 9 [4–14] |
| width 3, depth 0-1 | 66 [48–80] | 28 [18–43] | 5 [2–10] |
| width 3, depth 2-3 | 28 [19–33] | 66 [62–73] | 6 [2–10] |
| width 3, depth 4-6 | 30 [23–38] | 66 [58–73] | 4 [3–6] |
| width 3, depth 7+ | 15 [8–36] | 74 [45–86] | 10 [4–24] |
| width 3, depth none | 12 [8–18] | 78 [73–86] | 10 [4–12] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 53 [45–62] | 42 [34–50] | 4 [4–5] |
| level 1 | 18 [11–25] | 73 [66–80] | 9 [5–11] |
| level 2 | 9 [9–9] | 77 [77–77] | 14 [14–14] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 73 [60–88] |
| p_max 0.5–0.8 | 73 [66–80] |
| p_max 0.8–1.01 | 71 [36–100] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 70 | 16 | 54 |
| possible, not most likely | 63 | 7 | 56 |
| ruled out | 40 | 0 | 40 |
| all | 173 | 23 | 150 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 15 [9–21] | 8 [4–12] |
| min(p, 1−p) 0.1–0.3 | 14 [10–17] | 6 [4–8] |
| min(p, 1−p) 0.3–0.51 | 20 [15–26] | 11 [8–15] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 30 [15–45] | 65 [50–80] | 20 [5–35] |
| width 2 | 15 [0–30] | 45 [20–70] | 5 [0–15] |
| width 3 | 15 [0–30] | 60 [40–80] | 5 [0–15] |
| all | 20 [12–27] | 57 [45–68] | 10 [3–17] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 20 | 18 | 160 | 57 of 1007 | 18 of 122 |
| 2 | 20 | 20 | 158 | 58 of 700 | 8 of 122 |
| 3 | 20 | 20 | 160 | 105 of 795 | 12 of 144 |
| all | 60 | 58 | 478 | 220 of 2502 | 38 of 388 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 0.72 [0.65–0.77] | 0.65 [0.58–0.71] | 0.58 [0.51–0.66] | 0.29 [0.24–0.33] |
| width 2 | 0.54 [0.49–0.58] | 0.46 [0.41–0.51] | 0.38 [0.32–0.44] | 0.30 [0.23–0.36] |
| width 3 | 0.52 [0.43–0.62] | 0.41 [0.32–0.53] | 0.31 [0.19–0.44] | 0.27 [0.20–0.32] |
| before snap | 0.60 [0.58–0.64] | 0.51 [0.48–0.55] | 0.42 [0.37–0.47] | 0.33 [0.30–0.35] |
| from snap | 0.58 [0.51–0.65] | 0.50 [0.43–0.58] | 0.42 [0.35–0.51] | 0.25 [0.18–0.30] |
| all | 0.59 [0.55–0.64] | 0.51 [0.47–0.56] | 0.42 [0.38–0.47] | 0.29 [0.24–0.32] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 56.9 | [46.9–65.0] | [46.8–66.4] | 160 → 94 (0.047) | 57.4 [45.0–66.8] |
| verdict correct | width 2 | 36.1 | [28.7–43.8] | [28.5–44.4] | 158 → 138 (0.010) | 35.4 [26.9–47.5] |
| verdict correct | width 3 | 28.7 | [16.9–41.2] | [17.8–42.9] | 160 → 47 (0.160) | 31.0 [18.2–45.0] |
| verdict correct | all | 40.6 | [34.2–47.5] | [33.8–47.8] | 478 → 185 (0.034) | 40.1 [33.2–50.0] |
| all 12 sheet answers right | width 1 | 28.1 | [20.0–37.5] | [19.6–38.6] | 160 → 83 (0.061) | 28.9 [19.8–42.6] |
| all 12 sheet answers right | width 2 | 5.7 | [1.3–12.0] | [2.1–14.7] | 158 → 60 (0.111) | 8.3 [3.2–25.0] |
| all 12 sheet answers right | width 3 | 9.4 | [0.6–23.1] | [2.5–29.5] | 160 → 20 (0.474) | 13.0 [4.3–33.2] |
| all 12 sheet answers right | all | 14.4 | [8.4–23.0] | [8.0–24.6] | 478 → 69 (0.126) | 16.8 [10.0–28.9] |
| account valid | width 1 | 33.8 | [20.6–46.9] | [21.7–48.4] | 160 → 45 (0.173) | 35.4 [23.1–50.0] |
| account valid | width 2 | 14.6 | [7.5–25.0] | [7.4–26.6] | 158 → 52 (0.138) | 16.8 [9.1–31.0] |
| account valid | width 3 | 13.1 | [1.9–28.7] | [4.4–33.2] | 160 → 21 (0.440) | 16.8 [6.3–35.4] |
| account valid | all | 20.5 | [11.7–31.7] | [11.7–33.4] | 478 → 52 (0.176) | 23.1 [14.2–37.8] |
| sheet statements right | width 1 | 71.6 | [64.5–77.3] | [64.4–77.8] | 1920 → 172 (0.053) | – |
| sheet statements right | width 2 | 54.0 | [49.1–58.4] | [49.2–58.8] | 1896 → 412 (0.019) | – |
| sheet statements right | width 3 | 51.8 | [43.4–61.6] | [42.1–61.4] | 1920 → 99 (0.096) | – |
| sheet statements right | all | 59.1 | [55.0–64.0] | [54.1–64.0] | 5736 → 380 (0.025) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

4092 rows, 2023 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 0.71 [0.34–1.49] |
| width 3 | 0.66 [0.34–1.28] |
| depth 2–3 | 0.30 [0.22–0.42] |
| depth 4–6 | 0.28 [0.18–0.45] |
| depth 7+ | 0.16 [0.08–0.33] |
| not derivable by unit propagation | 0.12 [0.06–0.24] |
| formal rendering | 1.79 [1.31–2.45] |
| before the snap point | 1.00 [0.75–1.34] |

### G2. Verdict correct after the snap point

240 rows, 129 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 1.14 [0.19–6.75] |
| width 3 | 0.90 [0.31–2.60] |
| settles by combination | 0.20 [0.06–0.72] |
| culprit at level ≥ 1 | 0.90 [0.40–2.02] |
| formal rendering | 1.67 [0.87–3.20] |
| offset > 0 | 0.83 [0.39–1.73] |

### G3. Verdict over-claim before the snap point

238 rows, 173 positive.

| term | odds ratio [95% CI] |
|---|---|
| p_max (per 0.1) | 0.96 [0.63–1.48] |
| width 2 | 1.90 [0.85–4.22] |
| width 3 | 4.53 [2.90–7.09] |
| formal rendering | 0.50 [0.30–0.84] |
