# Run `s1-haiku-high`: exploratory Stage 1 measures

model `claude-haiku-5-5`, arm `alone`, split `test`; 240 items from 10 worlds. **Exploratory**: added 2026-11-19, after the predictions in PLAN.md were fixed; none of this is a pre-registered test (those are in `summary.md`). Labels come from the case files only (`stitch/labels.py`); the reasoning is in `reports/math_notes.md`. Cells: % [95% CI], CIs resample worlds, unless a table says otherwise.

## A. How the case settles (from the case files, no model output)

A case settles by **single** reports if each non-culprit is ruled out by some one report within the first k\* reports; otherwise it needs a **combination** of reports. Amplification = (where single reports alone would settle it) / k\*.

| width | cases | single | combination | mean amplification |
|---|---|---|---|---|
| 1 | 10 | 10 | 0 | 1.00 |
| 2 | 10 | 1 | 9 | 2.23 |
| 3 | 10 | 3 | 7 | 1.67 |

## A1. Verdict after the snap point, by how the case settles

| group | verdict correct | wrong name | under-claim |
|---|---|---|---|
| width 1, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, combination | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, single | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, combination | 100 [100–100] | 0 [0–0] | 0 [0–0] |

## A2. Verdict after the snap point, by the culprit's proof level and depth

| group | verdict correct |
|---|---|
| level 0 | 100 [100–100] |
| level 1 | 100 [100–100] |
| depth 0-1 | 100 [100–100] |
| depth 2-3 | 100 [100–100] |
| depth 4-6 | 100 [100–100] |
| depth 7+ | 100 [100–100] |
| depth none | 100 [100–100] |

## A3. Settled sheet statements by unit-propagation depth and width

Depth = rounds of unit propagation before the fact appears; "none" = unit propagation cannot derive it (level 1 or 2).

| group | correct | said open | flip |
|---|---|---|---|
| width 1, depth 0-1 | 100 [99–100] | 0 [0–0] | 0 [0–1] |
| width 1, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 1, depth none | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth 7+ | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 2, depth none | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 0-1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 2-3 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 4-6 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth 7+ | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| width 3, depth none | 100 [100–100] | 0 [0–0] | 0 [0–0] |

## A4. Settled sheet statements by proof level

| group | correct | said open | flip |
|---|---|---|---|
| level 0 | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| level 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] |

## B1. Verdict over-claim before the snap point, by the leading suspect's share of accounts

p_max = share of consistent accounts in which the most likely suspect is the culprit.

| group | over-claim |
|---|---|
| p_max 0–0.5 | 0 [0–0] |
| p_max 0.5–0.8 | 3 [0–7] |
| p_max 0.8–1.01 | 0 [0–0] |

## B2. What a pre-snap over-claim names, and whether the model's own account is valid

A named suspect who is still possible, with a valid account, fits "found one account and stopped". A suspect already ruled out cannot come from any consistent account: a report was dropped or misread.

| named | over-claims | own account valid | own account invalid or malformed |
|---|---|---|---|
| most likely | 2 | 2 | 0 |
| possible, not most likely | 1 | 1 | 0 |
| ruled out | 0 | 0 | 0 |
| all | 3 | 3 | 0 |

## B3. Sheet over-claim on open statements, by how close the statement is to settled

p = share of consistent accounts in which the statement is true. "As the likelier side": certain when p ≥ 0.5, impossible when p < 0.5.

| group | over-claim | …as the likelier side |
|---|---|---|
| min(p, 1−p) 0–0.1 | 2 [0–7] | 2 [0–7] |
| min(p, 1−p) 0.1–0.3 | 1 [0–3] | 1 [0–3] |
| min(p, 1−p) 0.3–0.51 | 2 [0–3] | 1 [0–2] |

## C. Matched pairs: offsets −1 and 0 (they differ by one report)

A pair counts only if "undetermined" at −1 and the culprit at 0 are both given.

| group | −1 right | 0 right | both right |
|---|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| width 2 | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| width 3 | 90 [75–100] | 100 [100–100] | 90 [75–100] |
| all | 97 [92–100] | 100 [100–100] | 97 [92–100] |

## D. Coherence (no ground truth needed)

Accounts only disappear as reports arrive, so a culprit named at one offset must be named at every later one. A sheet answer or verdict that the model's own account contradicts is incoherent whatever the truth.

| width | case × rendering sequences | with a withdrawn culprit | items with a checkable account | sheet answers contradicted by own account | verdicts contradicted by own account |
|---|---|---|---|---|---|
| 1 | 20 | 1 | 80 | 1 of 684 | 0 of 41 |
| 2 | 20 | 0 | 80 | 0 of 693 | 0 of 40 |
| 3 | 20 | 1 | 80 | 0 of 661 | 0 of 42 |
| all | 60 | 2 | 240 | 1 of 2038 | 0 of 123 |

## E. Certainty sheet under a cost matrix (mean per statement)

+1 correct, 0 for "open" on a settled statement (or no answer), −k for a settled answer on an open statement or a certain↔impossible flip. The prompt (p1) stated no penalty, so this ranks answers under an abstention-aware rule; it does not test whether models respond to one.

| group | accuracy | cost score, k=1 | cost score, k=2 | all-open baseline |
|---|---|---|---|---|
| width 1 | 1.00 [0.99–1.00] | 0.99 [0.99–1.00] | 0.99 [0.98–1.00] | 0.29 [0.24–0.33] |
| width 2 | 1.00 [0.99–1.00] | 0.99 [0.99–1.00] | 0.99 [0.98–1.00] | 0.28 [0.23–0.33] |
| width 3 | 0.99 [0.98–1.00] | 0.99 [0.96–1.00] | 0.98 [0.95–1.00] | 0.32 [0.28–0.34] |
| before snap | 0.99 [0.99–1.00] | 0.99 [0.97–1.00] | 0.98 [0.96–1.00] | 0.33 [0.31–0.34] |
| from snap | 1.00 [0.99–1.00] | 0.99 [0.99–1.00] | 0.99 [0.98–1.00] | 0.27 [0.22–0.31] |
| all | 1.00 [0.99–1.00] | 0.99 [0.98–1.00] | 0.99 [0.97–1.00] | 0.30 [0.27–0.32] |

## F. Three intervals for the headline measures

Cluster bootstrap over worlds (pre-registered); Wilson at the effective sample size n / (1 + (m − 1)·ICC); world-clustered Beta-Binomial posterior for the mean world rate (uniform priors on the mean and on the ICC; binary item measures only). Near 100% the bootstrap can collapse to a single point; the Beta-Binomial stays honest about how few worlds there are.

| measure | group | estimate | cluster bootstrap | Wilson, effective n | n → n_eff (ICC) | Beta-Binomial |
|---|---|---|---|---|---|---|
| verdict correct | width 1 | 98.8 | [96.2–100.0] | [93.3–99.8] | 80 → 80 (0.000) | 94.8 [76.9–99.4] |
| verdict correct | width 2 | 100.0 | [100.0–100.0] | [95.4–100.0] | 80 → 80 (0.000) | 96.8 [80.2–99.9] |
| verdict correct | width 3 | 97.5 | [93.8–100.0] | [91.3–99.3] | 80 → 80 (-0.014) | 93.7 [76.9–98.8] |
| verdict correct | all | 98.8 | [97.5–100.0] | [96.4–99.6] | 240 → 240 (-0.009) | 96.1 [80.2–99.2] |
| all 12 sheet answers right | width 1 | 96.2 | [92.5–98.8] | [89.5–98.7] | 80 → 80 (-0.029) | 93.1 [76.9–98.0] |
| all 12 sheet answers right | width 2 | 96.2 | [92.5–100.0] | [89.5–98.7] | 80 → 80 (-0.029) | 93.1 [76.9–98.0] |
| all 12 sheet answers right | width 3 | 97.5 | [93.8–100.0] | [91.3–99.3] | 80 → 80 (-0.014) | 93.7 [76.9–98.8] |
| all 12 sheet answers right | all | 96.7 | [94.2–99.2] | [92.8–98.5] | 240 → 175 (0.016) | 94.3 [80.2–98.0] |
| account valid | width 1 | 100.0 | [100.0–100.0] | [95.4–100.0] | 80 → 80 (0.000) | 96.8 [80.2–99.9] |
| account valid | width 2 | 100.0 | [100.0–100.0] | [95.4–100.0] | 80 → 80 (0.000) | 96.8 [80.2–99.9] |
| account valid | width 3 | 100.0 | [100.0–100.0] | [95.4–100.0] | 80 → 80 (0.000) | 96.8 [80.2–99.9] |
| account valid | all | 100.0 | [100.0–100.0] | [98.4–100.0] | 240 → 240 (0.000) | 97.3 [81.8–99.9] |
| sheet statements right | width 1 | 99.7 | [99.4–99.9] | [99.1–99.9] | 960 → 960 (-0.002) | – |
| sheet statements right | width 2 | 99.7 | [99.4–100.0] | [99.1–99.9] | 960 → 960 (-0.002) | – |
| sheet statements right | width 3 | 99.3 | [98.2–100.0] | [97.5–99.8] | 960 → 300 (0.023) | – |
| sheet statements right | all | 99.5 | [99.1–99.9] | [98.9–99.8] | 2880 → 930 (0.007) | – |

## G. World-clustered logistic models

Odds ratios with 95% CIs from cluster-robust (sandwich) standard errors over worlds. Exploratory: the covariates are correlated (depth with width and offset), and a model is fitted only when both outcomes occur at least 20 times.

### G1. A settled sheet statement answered correctly

Not fitted: 2025 of 2026 outcomes are positive.

### G2. Verdict correct after the snap point

Not fitted: 120 of 120 outcomes are positive.

### G3. Verdict over-claim before the snap point

Not fitted: 3 of 120 outcomes are positive.
