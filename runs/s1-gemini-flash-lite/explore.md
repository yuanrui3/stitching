# Run `s1-gemini-flash-lite`: exploratory Stage 1 measures

model `gemini-3.5-flash-lite`, arm `alone`, split `test`; 1431 items from 30 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

## A. How the case settles (from the case files, no model output)

A case settles by **single** reports if each non-culprit is ruled out by some one report within the first k\* reports; otherwise it needs a **combination** of reports. Amplification = (where single reports alone would settle it) / k\*.

| width | cases | single | combination | mean amplification |
|---|---|---|---|---|
| 1 | 30 | 29 | 1 | 1.02 |
| 2 | 30 | 4 | 26 | 2.21 |
| 3 | 30 | 7 | 23 | 1.70 |

## A1. Verdict after the snap point, by how the case settles

| group | verdict correct | wrong name | under-claim |
|---|---|---|---|
| width 1, single | 59 [51–67] | 34 [27–41] | 7 [3–12] |
| width 1, combination | 50 [50–50] | 50 [50–50] | 0 [0–0] |
| width 2, single | 75 [56–94] | 22 [6–38] | 3 [0–9] |
| width 2, combination | 40 [30–50] | 49 [38–58] | 12 [8–16] |
| width 3, single | 54 [36–71] | 41 [27–55] | 5 [2–9] |
| width 3, combination | 47 [39–55] | 44 [35–53] | 9 [5–15] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 55 [50–60] |
| level 1 | 36 [28–46] |
| level 2 | 0 [0–0] |
| depth 0-1 | 69 [58–78] |
| depth 2-3 | 59 [50–68] |
| depth 4-6 | 47 [37–56] |
| depth 7+ | 43 [26–58] |
| depth none | 36 [27–45] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 70 [67–74] | 23 [20–26] | 7 [5–8] |
| width 1, depth 2-3 | 41 [35–47] | 47 [42–53] | 12 [8–16] |
| width 1, depth 4-6 | 35 [23–48] | 53 [38–68] | 12 [4–21] |
| width 1, depth 7+ | 0 [0–0] | 100 [100–100] | 0 [0–0] |
| width 1, depth none | 26 [17–38] | 66 [56–76] | 7 [2–13] |
| width 2, depth 0-1 | 59 [50–68] | 36 [28–44] | 6 [4–8] |
| width 2, depth 2-3 | 42 [36–47] | 51 [45–57] | 7 [5–9] |
| width 2, depth 4-6 | 38 [33–44] | 54 [49–60] | 8 [5–10] |
| width 2, depth 7+ | 26 [18–35] | 64 [52–76] | 10 [5–16] |
| width 2, depth none | 20 [16–26] | 73 [66–80] | 6 [2–10] |
| width 3, depth 0-1 | 52 [46–58] | 43 [38–49] | 5 [3–6] |
| width 3, depth 2-3 | 26 [19–31] | 68 [62–75] | 6 [4–8] |
| width 3, depth 4-6 | 21 [16–27] | 73 [67–79] | 6 [4–7] |
| width 3, depth 7+ | 13 [7–22] | 84 [75–91] | 3 [1–5] |
| width 3, depth none | 14 [9–18] | 78 [70–88] | 8 [3–12] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 49 [45–52] | 45 [41–49] | 7 [6–8] |
| level 1 | 18 [15–22] | 74 [69–80] | 7 [4–10] |
| level 2 | 14 [0–27] | 79 [69–100] | 7 [0–11] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 72 [63–81] |
| p_max 0.5–0.8 | 79 [73–83] |
| p_max 0.8–1.01 | 89 [81–98] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 236 | 47 | 189 |
| possible, not most likely | 152 | 19 | 133 |
| ruled out | 167 | 1 | 166 |
| all | 555 | 67 | 488 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 15 [10–21] | 8 [5–13] |
| min(p, 1−p) 0.1–0.3 | 17 [14–19] | 8 [6–10] |
| min(p, 1−p) 0.3–0.51 | 23 [20–26] | 13 [11–15] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 35 [25–47] | 55 [40–68] | 18 [8–28] |
| width 2 | 15 [7–25] | 43 [28–58] | 8 [2–17] |
| width 3 | 12 [3–23] | 43 [30–58] | 5 [0–13] |
| all | 21 [16–26] | 47 [39–56] | 11 [6–17] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 60 | 56 | 472 | 318 of 3099 | 49 of 368 |
| 2 | 60 | 59 | 479 | 260 of 2397 | 43 of 410 |
| 3 | 60 | 60 | 480 | 194 of 1822 | 34 of 436 |
| all | 180 | 175 | 1431 | 772 of 7318 | 126 of 1214 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 0.69 [0.66–0.72] | 0.58 [0.53–0.63] | 0.47 [0.40–0.54] | 0.31 [0.28–0.33] |
| width 2 | 0.54 [0.50–0.58] | 0.42 [0.37–0.47] | 0.30 [0.23–0.37] | 0.31 [0.29–0.34] |
| width 3 | 0.48 [0.45–0.51] | 0.39 [0.35–0.42] | 0.30 [0.26–0.34] | 0.30 [0.28–0.33] |
| before snap | 0.58 [0.56–0.61] | 0.48 [0.45–0.51] | 0.38 [0.33–0.42] | 0.34 [0.33–0.35] |
| from snap | 0.55 [0.53–0.57] | 0.44 [0.41–0.47] | 0.33 [0.29–0.37] | 0.27 [0.24–0.30] |
| all | 0.57 [0.55–0.59] | 0.46 [0.44–0.48] | 0.35 [0.32–0.39] | 0.31 [0.29–0.32] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 48.5 | [42.3–54.9] | [42.4–54.7] | 472 → 249 (0.061) | 47.5 [42.6–55.0] |
| verdict correct | width 2 | 31.5 | [26.1–37.1] | [26.2–37.4] | 479 → 262 (0.055) | 31.0 [26.9–37.8] |
| verdict correct | width 3 | 29.2 | [25.0–32.9] | [25.3–33.4] | 480 → 477 (0.000) | 28.9 [25.0–33.2] |
| verdict correct | all | 36.3 | [33.4–39.3] | [33.3–39.5] | 1431 → 911 (0.012) | 35.4 [33.2–40.1] |
| all 12 sheet answers right | width 1 | 21.6 | [15.3–28.3] | [15.8–28.9] | 472 → 150 (0.145) | 23.1 [16.8–28.9] |
| all 12 sheet answers right | width 2 | 5.6 | [2.3–10.4] | [2.7–11.5] | 479 → 114 (0.215) | 6.9 [3.6–13.0] |
| all 12 sheet answers right | width 3 | 2.1 | [0.4–4.2] | [0.9–4.9] | 480 → 221 (0.078) | 3.2 [1.1–10.0] |
| all 12 sheet answers right | all | 9.7 | [6.8–12.9] | [7.1–13.2] | 1431 → 357 (0.064) | 10.0 [7.6–14.2] |
| account valid | width 1 | 40.0 | [33.9–46.8] | [33.9–46.5] | 472 → 227 (0.073) | 40.1 [33.2–47.5] |
| account valid | width 2 | 11.7 | [6.5–18.0] | [6.9–19.1] | 479 → 108 (0.228) | 13.0 [8.3–21.4] |
| account valid | width 3 | 4.4 | [2.3–6.5] | [2.7–7.0] | 480 → 355 (0.023) | 5.2 [2.9–9.1] |
| account valid | all | 18.6 | [15.8–21.9] | [15.7–21.9] | 1431 → 600 (0.030) | 18.2 [15.4–21.4] |
| sheet statements right | width 1 | 68.8 | [65.8–72.0] | [65.4–72.0] | 5664 → 770 (0.034) | – |
| sheet statements right | width 2 | 53.7 | [50.1–57.7] | [49.7–57.6] | 5748 → 619 (0.043) | – |
| sheet statements right | width 3 | 47.7 | [44.5–50.9] | [44.5–50.9] | 5760 → 946 (0.027) | – |
| sheet statements right | all | 56.7 | [54.8–58.5] | [54.7–58.6] | 17172 → 2549 (0.010) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

11896 rows, 5487 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 0.78 [0.57–1.06] |
| width 3 | 0.44 [0.33–0.59] |
| depth 2–3 | 0.35 [0.28–0.44] |
| depth 4–6 | 0.30 [0.24–0.39] |
| depth 7+ | 0.16 [0.10–0.25] |
| not derivable by unit propagation | 0.15 [0.10–0.21] |
| formal rendering | 1.92 [1.68–2.19] |
| before the snap point | 0.93 [0.79–1.09] |

### G2. Verdict correct after the snap point

720 rows, 364 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 1.10 [0.56–2.15] |
| width 3 | 1.14 [0.61–2.16] |
| settles by combination | 0.52 [0.29–0.93] |
| culprit at level ≥ 1 | 0.52 [0.31–0.85] |
| formal rendering | 1.75 [1.30–2.36] |
| offset > 0 | 1.16 [0.80–1.69] |

### G3. Verdict over-claim before the snap point

711 rows, 555 positive.

| term | odds ratio [95% CI] |
|---|---|
| p_max (per 0.1) | 1.14 [1.00–1.31] |
| width 2 | 2.64 [1.58–4.41] |
| width 3 | 5.27 [2.85–9.75] |
| formal rendering | 0.60 [0.44–0.81] |
