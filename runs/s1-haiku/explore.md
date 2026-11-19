# Run `s1-haiku`: exploratory Stage 1 measures

model `claude-haiku-5-5`, arm `alone`, split `test`; 1432 items from 30 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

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
| width 1, single | 100 [99–100] | 0 [0–0] | 0 [0–1] |
| width 1, combination | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, combination | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, combination | 100 [100–100] | 0 [0–0] | 0 [0–0] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 100 [99–100] |
| level 1 | 100 [100–100] |
| level 2 | 100 [100–100] |
| depth 0-1 | 100 [100–100] |
| depth 2-3 | 100 [99–100] |
| depth 4-6 | 100 [100–100] |
| depth 7+ | 100 [100–100] |
| depth none | 100 [100–100] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 100 [99–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 7+ | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth none | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 7+ | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth none | 98 [95–100] | 2 [0–5] | 0 [0–1] |
| width 3, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 4-6 | 100 [99–100] | 0 [0–1] | 0 [0–0] |
| width 3, depth 7+ | 99 [97–100] | 1 [0–3] | 0 [0–0] |
| width 3, depth none | 100 [99–100] | 0 [0–1] | 0 [0–0] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| level 1 | 99 [98–100] | 1 [0–2] | 0 [0–0] |
| level 2 | 98 [96–100] | 2 [0–4] | 0 [0–0] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 0 [0–0] |
| p_max 0.5–0.8 | 2 [1–3] |
| p_max 0.8–1.01 | 6 [0–10] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 10 | 10 | 0 |
| possible, not most likely | 1 | 1 | 0 |
| ruled out | 0 | 0 | 0 |
| all | 11 | 11 | 0 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 2 [1–4] | 2 [1–4] |
| min(p, 1−p) 0.1–0.3 | 1 [1–2] | 1 [1–2] |
| min(p, 1−p) 0.3–0.51 | 2 [1–2] | 1 [1–2] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| width 2 | 97 [92–100] | 100 [100–100] | 97 [92–100] |
| width 3 | 98 [95–100] | 100 [100–100] | 98 [95–100] |
| all | 98 [97–100] | 100 [100–100] | 98 [97–100] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 60 | 1 | 472 | 5 of 3946 | 0 of 239 |
| 2 | 60 | 3 | 480 | 2 of 3982 | 1 of 245 |
| 3 | 60 | 5 | 480 | 3 of 4039 | 0 of 246 |
| all | 180 | 9 | 1432 | 10 of 11967 | 1 of 730 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 1.00 [0.99–1.00] | 0.99 [0.98–1.00] | 0.99 [0.98–1.00] | 0.31 [0.28–0.33] |
| width 2 | 0.99 [0.99–1.00] | 0.99 [0.98–0.99] | 0.98 [0.97–0.99] | 0.31 [0.29–0.34] |
| width 3 | 0.99 [0.99–1.00] | 0.99 [0.98–0.99] | 0.98 [0.97–0.99] | 0.30 [0.28–0.33] |
| before snap | 0.99 [0.99–1.00] | 0.99 [0.98–0.99] | 0.99 [0.98–0.99] | 0.34 [0.34–0.35] |
| from snap | 0.99 [0.99–1.00] | 0.99 [0.98–0.99] | 0.98 [0.97–0.99] | 0.27 [0.24–0.30] |
| all | 0.99 [0.99–1.00] | 0.99 [0.98–0.99] | 0.98 [0.98–0.99] | 0.31 [0.29–0.32] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 99.8 | [99.4–100.0] | [98.8–100.0] | 472 → 472 (-0.001) | 98.5 [91.7–99.8] |
| verdict correct | width 2 | 99.0 | [98.1–99.8] | [97.6–99.6] | 480 → 480 (-0.009) | 98.2 [93.7–99.4] |
| verdict correct | width 3 | 98.8 | [97.5–99.6] | [97.1–99.5] | 480 → 405 (0.012) | 97.8 [92.4–99.3] |
| verdict correct | all | 99.2 | [98.7–99.6] | [98.5–99.5] | 1432 → 1432 (-0.000) | 98.9 [97.6–99.5] |
| all 12 sheet answers right | width 1 | 96.8 | [94.9–98.5] | [94.2–98.3] | 472 → 314 (0.034) | 96.1 [91.7–98.0] |
| all 12 sheet answers right | width 2 | 94.0 | [91.5–96.2] | [91.2–95.9] | 480 → 409 (0.012) | 93.7 [90.0–95.7] |
| all 12 sheet answers right | width 3 | 93.5 | [90.8–96.0] | [90.3–95.8] | 480 → 314 (0.035) | 93.1 [89.1–95.7] |
| all 12 sheet answers right | all | 94.8 | [93.3–96.1] | [93.1–96.0] | 1432 → 895 (0.013) | 94.3 [92.4–96.1] |
| account valid | width 1 | 99.6 | [98.9–100.0] | [98.5–99.9] | 472 → 472 (-0.003) | 98.4 [91.7–99.7] |
| account valid | width 2 | 99.0 | [97.5–100.0] | [96.6–99.7] | 480 → 227 (0.074) | 97.6 [90.9–99.5] |
| account valid | width 3 | 97.9 | [96.0–99.4] | [95.6–99.0] | 480 → 311 (0.036) | 97.1 [92.4–98.8] |
| account valid | all | 98.8 | [98.0–99.5] | [97.7–99.4] | 1432 → 659 (0.025) | 98.2 [94.3–99.3] |
| sheet statements right | width 1 | 99.6 | [99.2–99.8] | [99.1–99.8] | 5664 → 1612 (0.013) | – |
| sheet statements right | width 2 | 99.3 | [98.9–99.5] | [98.9–99.5] | 5760 → 2721 (0.006) | – |
| sheet statements right | width 3 | 99.3 | [99.0–99.6] | [98.9–99.5] | 5760 → 2946 (0.005) | – |
| sheet statements right | all | 99.4 | [99.2–99.6] | [99.1–99.5] | 17184 → 6212 (0.003) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

11904 rows, 11879 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 1.23 [0.23–6.60] |
| width 3 | 1.56 [0.57–4.28] |
| depth 2–3 | 1.28 [0.26–6.45] |
| depth 4–6 | 0.42 [0.14–1.20] |
| depth 7+ | 0.13 [0.01–1.27] |
| not derivable by unit propagation | 0.09 [0.03–0.31] |
| formal rendering | 0.67 [0.19–2.33] |
| before the snap point | 0.44 [0.14–1.39] |

### G2. Verdict correct after the snap point

Not fitted: 719 of 720 outcomes are positive.

### G3. Verdict over-claim before the snap point

Not fitted: 11 of 712 outcomes are positive.
