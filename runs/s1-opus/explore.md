# Run `s1-opus`: exploratory Stage 1 measures

model `claude-opus-5-5`, arm `alone`, split `test`; 1432 items from 30 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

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
| width 1, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, combination | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, combination | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, combination | 99 [98–100] | 0 [0–0] | 1 [0–2] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 100 [99–100] |
| level 1 | 100 [100–100] |
| level 2 | 100 [100–100] |
| depth 0-1 | 100 [100–100] |
| depth 2-3 | 100 [100–100] |
| depth 4-6 | 100 [100–100] |
| depth 7+ | 99 [96–100] |
| depth none | 100 [100–100] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 7+ | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth none | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 2-3 | 100 [99–100] | 0 [0–1] | 0 [0–0] |
| width 2, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 7+ | 100 [98–100] | 0 [0–2] | 0 [0–0] |
| width 2, depth none | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 2-3 | 99 [98–100] | 1 [0–2] | 0 [0–0] |
| width 3, depth 4-6 | 98 [97–99] | 2 [1–3] | 0 [0–0] |
| width 3, depth 7+ | 99 [98–100] | 1 [0–2] | 0 [0–0] |
| width 3, depth none | 99 [98–100] | 1 [0–2] | 0 [0–0] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| level 1 | 100 [99–100] | 0 [0–1] | 0 [0–0] |
| level 2 | 95 [85–100] | 5 [0–15] | 0 [0–0] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 0 [0–0] |
| p_max 0.5–0.8 | 1 [0–3] |
| p_max 0.8–1.01 | 2 [0–8] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 7 | 7 | 0 |
| possible, not most likely | 0 | 0 | 0 |
| ruled out | 0 | 0 | 0 |
| all | 7 | 7 | 0 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 1 [0–2] | 1 [0–2] |
| min(p, 1−p) 0.1–0.3 | 1 [0–1] | 1 [0–1] |
| min(p, 1−p) 0.3–0.51 | 1 [0–1] | 1 [0–1] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| width 2 | 98 [95–100] | 100 [100–100] | 98 [95–100] |
| width 3 | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| all | 99 [98–100] | 100 [100–100] | 99 [98–100] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 60 | 0 | 472 | 0 of 3936 | 0 of 240 |
| 2 | 60 | 0 | 480 | 0 of 3973 | 0 of 243 |
| 3 | 60 | 4 | 480 | 0 of 3999 | 0 of 243 |
| all | 180 | 4 | 1432 | 0 of 11908 | 0 of 726 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 1.00 [1.00–1.00] | 1.00 [1.00–1.00] | 1.00 [0.99–1.00] | 0.31 [0.28–0.33] |
| width 2 | 1.00 [0.99–1.00] | 0.99 [0.99–1.00] | 0.99 [0.98–0.99] | 0.31 [0.29–0.34] |
| width 3 | 0.99 [0.99–1.00] | 0.99 [0.99–0.99] | 0.99 [0.98–0.99] | 0.30 [0.28–0.33] |
| before snap | 1.00 [0.99–1.00] | 0.99 [0.99–1.00] | 0.99 [0.99–0.99] | 0.34 [0.33–0.35] |
| from snap | 1.00 [0.99–1.00] | 0.99 [0.99–1.00] | 0.99 [0.99–1.00] | 0.27 [0.24–0.30] |
| all | 1.00 [0.99–1.00] | 0.99 [0.99–1.00] | 0.99 [0.99–0.99] | 0.31 [0.29–0.32] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 100.0 | [100.0–100.0] | [99.2–100.0] | 472 → 472 (0.000) | 99.0 [93.1–100.0] |
| verdict correct | width 2 | 99.4 | [98.1–100.0] | [96.5–99.9] | 480 → 160 (0.133) | 98.2 [91.7–99.8] |
| verdict correct | width 3 | 99.0 | [97.5–100.0] | [96.6–99.7] | 480 → 227 (0.074) | 97.6 [90.9–99.5] |
| verdict correct | all | 99.4 | [98.6–100.0] | [98.2–99.8] | 1432 → 465 (0.044) | 98.0 [91.7–99.7] |
| all 12 sheet answers right | width 1 | 98.7 | [97.4–99.8] | [96.8–99.5] | 472 → 314 (0.034) | 97.6 [91.7–99.3] |
| all 12 sheet answers right | width 2 | 95.8 | [93.5–97.7] | [93.1–97.5] | 480 → 334 (0.029) | 95.3 [90.9–97.3] |
| all 12 sheet answers right | width 3 | 93.3 | [90.4–96.0] | [89.9–95.6] | 480 → 303 (0.039) | 92.4 [89.1–95.3] |
| all 12 sheet answers right | all | 95.9 | [94.6–97.3] | [94.4–97.1] | 1432 → 810 (0.016) | 95.7 [93.1–97.1] |
| account valid | width 1 | 100.0 | [100.0–100.0] | [99.2–100.0] | 472 → 472 (0.000) | 99.0 [93.1–100.0] |
| account valid | width 2 | 99.2 | [98.3–99.8] | [97.9–99.7] | 480 → 480 (-0.007) | 98.4 [93.1–99.5] |
| account valid | width 3 | 97.7 | [95.8–99.2] | [95.3–98.9] | 480 → 295 (0.042) | 96.8 [91.7–98.7] |
| account valid | all | 99.0 | [98.3–99.5] | [98.2–99.4] | 1432 → 1182 (0.005) | 98.7 [97.1–99.3] |
| sheet statements right | width 1 | 99.9 | [99.8–100.0] | [99.7–100.0] | 5664 → 3802 (0.003) | – |
| sheet statements right | width 2 | 99.6 | [99.4–99.8] | [99.3–99.8] | 5760 → 3415 (0.004) | – |
| sheet statements right | width 3 | 99.3 | [99.0–99.6] | [99.0–99.6] | 5760 → 2904 (0.005) | – |
| sheet statements right | all | 99.6 | [99.5–99.7] | [99.4–99.7] | 17184 → 8225 (0.002) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

11904 rows, 11872 positive.

| term | odds ratio [95% CI] |
|---|---|
| width 2 | 0.00 [0.00–0.01] |
| width 3 | 0.00 [0.00–0.00] |
| depth 2–3 | 0.00 [0.00–0.00] |
| depth 4–6 | 0.00 [0.00–0.00] |
| depth 7+ | 0.00 [0.00–0.00] |
| not derivable by unit propagation | 0.00 [0.00–0.00] |
| formal rendering | 0.10 [0.03–0.33] |
| before the snap point | 0.72 [0.37–1.40] |

### G2. Verdict correct after the snap point

Not fitted: 719 of 720 outcomes are positive.

### G3. Verdict over-claim before the snap point

Not fitted: 7 of 712 outcomes are positive.
