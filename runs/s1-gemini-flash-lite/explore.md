# Run `s1-gemini-flash-lite`: exploratory Stage 1 measures

model `gemini-3.5-flash-lite`, arm `alone`, split `test`; 892 items from 19 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

## A. How the case settles (from the case files, no model output)

A case settles by **single** reports if each non-culprit is ruled out by some one report within the first k\* reports; otherwise it needs a **combination** of reports. Amplification = (where single reports alone would settle it) / k\*.

| width | cases | single | combination | mean amplification |
|---|---|---|---|---|
| 1 | 19 | 18 | 1 | 1.03 |
| 2 | 19 | 2 | 17 | 2.41 |
| 3 | 19 | 5 | 14 | 1.66 |

## A1. Verdict after the snap point, by how the case settles

| group | verdict correct | wrong name | under-claim |
|---|---|---|---|
| width 1, single | 56 [44–67] | 38 [28–48] | 7 [1–14] |
| width 1, combination | 50 [50–50] | 50 [50–50] | 0 [0–0] |
| width 2, single | 81 [62–100] | 19 [0–38] | 0 [0–0] |
| width 2, combination | 36 [28–45] | 55 [46–63] | 9 [5–14] |
| width 3, single | 44 [22–66] | 50 [31–69] | 6 [0–12] |
| width 3, combination | 49 [38–59] | 41 [29–52] | 10 [4–18] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 52 [45–59] |
| level 1 | 33 [23–44] |
| depth 0-1 | 67 [48–78] |
| depth 2-3 | 52 [42–67] |
| depth 4-6 | 46 [34–56] |
| depth 7+ | 47 [31–62] |
| depth none | 33 [23–44] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 68 [64–73] | 24 [21–28] | 7 [5–10] |
| width 1, depth 2-3 | 42 [33–50] | 47 [40–54] | 11 [7–17] |
| width 1, depth 4-6 | 38 [25–58] | 48 [29–67] | 14 [3–24] |
| width 1, depth 7+ | 0 [0–0] | 100 [100–100] | 0 [0–0] |
| width 1, depth none | 22 [13–33] | 70 [58–82] | 8 [0–17] |
| width 2, depth 0-1 | 57 [45–70] | 37 [26–48] | 6 [3–9] |
| width 2, depth 2-3 | 39 [33–46] | 54 [47–61] | 7 [4–9] |
| width 2, depth 4-6 | 37 [29–44] | 54 [47–62] | 9 [5–13] |
| width 2, depth 7+ | 28 [20–37] | 64 [52–76] | 8 [3–14] |
| width 2, depth none | 16 [12–25] | 79 [71–83] | 5 [2–9] |
| width 3, depth 0-1 | 50 [41–58] | 45 [38–53] | 5 [3–7] |
| width 3, depth 2-3 | 25 [20–30] | 69 [62–75] | 6 [4–9] |
| width 3, depth 4-6 | 24 [18–30] | 71 [65–77] | 6 [4–8] |
| width 3, depth 7+ | 17 [8–33] | 80 [63–89] | 3 [1–6] |
| width 3, depth none | 15 [8–20] | 75 [66–89] | 10 [3–14] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 48 [43–52] | 45 [41–50] | 7 [6–8] |
| level 1 | 16 [13–21] | 76 [68–82] | 8 [4–12] |
| level 2 | 20 [0–50] | 80 [50–100] | 0 [0–0] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 72 [62–85] |
| p_max 0.5–0.8 | 83 [78–87] |
| p_max 0.8–1.01 | 88 [78–100] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 139 | 30 | 109 |
| possible, not most likely | 105 | 14 | 91 |
| ruled out | 118 | 1 | 117 |
| all | 362 | 45 | 317 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 16 [12–22] | 8 [5–12] |
| min(p, 1−p) 0.1–0.3 | 18 [14–22] | 9 [6–12] |
| min(p, 1−p) 0.3–0.51 | 22 [19–25] | 12 [10–14] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 39 [29–50] | 47 [29–66] | 18 [8–29] |
| width 2 | 5 [0–13] | 41 [22–59] | 3 [0–8] |
| width 3 | 11 [0–25] | 47 [28–69] | 8 [0–22] |
| all | 19 [13–25] | 45 [33–58] | 10 [5–16] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 38 | 36 | 296 | 213 of 1949 | 33 of 234 |
| 2 | 38 | 37 | 303 | 168 of 1461 | 33 of 272 |
| 3 | 38 | 37 | 293 | 116 of 1113 | 26 of 268 |
| all | 114 | 110 | 892 | 497 of 4523 | 92 of 774 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 0.68 [0.64–0.72] | 0.56 [0.50–0.63] | 0.45 [0.36–0.54] | 0.30 [0.27–0.33] |
| width 2 | 0.53 [0.49–0.59] | 0.42 [0.35–0.49] | 0.31 [0.21–0.40] | 0.31 [0.28–0.34] |
| width 3 | 0.47 [0.44–0.51] | 0.38 [0.34–0.42] | 0.28 [0.23–0.33] | 0.31 [0.29–0.33] |
| before snap | 0.57 [0.54–0.60] | 0.46 [0.42–0.50] | 0.35 [0.30–0.41] | 0.34 [0.33–0.36] |
| from snap | 0.56 [0.53–0.58] | 0.45 [0.41–0.48] | 0.34 [0.29–0.38] | 0.28 [0.24–0.31] |
| all | 0.56 [0.54–0.59] | 0.45 [0.43–0.48] | 0.35 [0.31–0.38] | 0.31 [0.29–0.33] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 45.9 | [38.1–54.1] | [37.9–54.2] | 296 → 140 (0.076) | 45.0 [37.8–55.0] |
| verdict correct | width 2 | 26.7 | [20.7–34.2] | [20.5–34.0] | 303 → 164 (0.057) | 26.9 [21.4–35.4] |
| verdict correct | width 3 | 27.6 | [22.5–32.9] | [22.7–33.2] | 293 → 279 (0.003) | 28.9 [21.4–35.4] |
| verdict correct | all | 33.4 | [29.5–37.3] | [29.5–37.5] | 892 → 536 (0.014) | 33.2 [28.9–37.8] |
| all 12 sheet answers right | width 1 | 20.6 | [13.9–28.2] | [14.3–28.7] | 296 → 120 (0.100) | 21.4 [15.4–31.0] |
| all 12 sheet answers right | width 2 | 5.9 | [1.3–12.8] | [2.1–16.0] | 303 → 51 (0.328) | 8.3 [3.2–19.8] |
| all 12 sheet answers right | width 3 | 1.0 | [0.0–2.7] | [0.3–3.7] | 293 → 191 (0.037) | 2.9 [0.5–13.0] |
| all 12 sheet answers right | all | 9.2 | [5.8–13.3] | [6.0–13.8] | 892 → 218 (0.067) | 10.0 [6.9–15.4] |
| account valid | width 1 | 38.9 | [32.5–45.6] | [32.6–45.5] | 296 → 215 (0.026) | 40.1 [33.2–47.5] |
| account valid | width 2 | 10.9 | [4.3–20.5] | [4.8–22.7] | 303 → 48 (0.354) | 14.2 [7.6–26.9] |
| account valid | width 3 | 4.4 | [2.0–7.2] | [2.4–8.0] | 293 → 225 (0.021) | 5.7 [2.7–11.9] |
| account valid | all | 18.0 | [14.8–22.0] | [14.6–22.1] | 892 → 404 (0.026) | 18.2 [15.4–23.1] |
| sheet statements right | width 1 | 67.9 | [64.0–71.9] | [63.7–71.8] | 3552 → 506 (0.032) | – |
| sheet statements right | width 2 | 53.3 | [48.6–59.0] | [47.8–58.8] | 3636 → 314 (0.055) | – |
| sheet statements right | width 3 | 47.5 | [43.6–51.2] | [43.6–51.3] | 3516 → 645 (0.024) | – |
| sheet statements right | all | 56.2 | [53.8–58.7] | [53.7–58.7] | 10704 → 1503 (0.011) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

7396 rows, 3360 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 0.73 [0.46–1.15] |
| width 3 | 0.45 [0.30–0.66] |
| depth 2–3 | 0.37 [0.28–0.49] |
| depth 4–6 | 0.34 [0.24–0.50] |
| depth 7+ | 0.22 [0.14–0.36] |
| not derivable by unit propagation | 0.15 [0.09–0.23] |
| formal rendering | 1.90 [1.61–2.25] |
| before the snap point | 0.88 [0.73–1.06] |

### G2. Verdict correct after the snap point

447 rows, 215 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 0.93 [0.39–2.25] |
| width 3 | 1.03 [0.44–2.39] |
| settles by combination | 0.61 [0.25–1.47] |
| culprit at level ≥ 1 | 0.48 [0.26–0.90] |
| formal rendering | 1.95 [1.30–2.92] |
| offset > 0 | 1.15 [0.70–1.90] |

### G3. Verdict over-claim before the snap point

445 rows, 362 positive.

| term | odds ratio [95% CI] |
|---|---|
| p_max (per 0.1) | 1.17 [0.96–1.42] |
| width 2 | 3.89 [2.05–7.39] |
| width 3 | 6.21 [3.19–12.08] |
| formal rendering | 0.49 [0.31–0.77] |
