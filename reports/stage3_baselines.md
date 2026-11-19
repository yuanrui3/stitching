# Stage 3 baselines: how far shallow strategies get on the liars

Model-free, CPU only: `python scripts/stage3_baselines.py`. Each strategy is scored with the scorer used for model answers. Cells: % [95% CI], CIs resample worlds. "Route" is the shallowest check that finds exactly the true liars (`stitch/liar_labels.py`); the theory is in `reports/math_notes.md`, section 5.

## Test cases (270)

| strategy | exact, 0 liars | exact, 1 liar | exact, 2 liars | exact, all | repair valid | false accusations per honest witness | liars missed per liar |
|---|---|---|---|---|---|---|---|
| name nobody | 100 [100–100] | 0 [0–0] | 0 [0–0] | 33 [33–33] | 33 [33–33] | 0 [0–0] | 100 [100–100] |
| self-check | 100 [100–100] | 27 [19–36] | 11 [6–17] | 46 [43–49] | 46 [43–49] | 0 [0–0] | 73 [69–77] |
| pairwise | 100 [100–100] | 96 [91–99] | 94 [90–99] | 97 [94–99] | 97 [94–99] | 1 [0–1] | 4 [1–6] |
| the rule | 100 [100–100] | 100 [100–100] | 100 [100–100] | 100 [100–100] | 100 [100–100] | 0 [0–0] | 0 [0–0] |

Cases with liars, by route:

| strategy | exact, route self-check | exact, route pairwise | exact, route higher-order |
|---|---|---|---|
| name nobody | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| self-check | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| pairwise | 100 [100–100] | 100 [100–100] | 47 [21–72] |
| the rule | 100 [100–100] | 100 [100–100] | 100 [100–100] |

Cases by route (liars: self-check / pairwise / higher-order): 1 liar: 24 / 58 / 8; 2 liars: 10 / 71 / 9

## Dev cases (90)

| strategy | exact, 0 liars | exact, 1 liar | exact, 2 liars | exact, all | repair valid | false accusations per honest witness | liars missed per liar |
|---|---|---|---|---|---|---|---|
| name nobody | 100 [100–100] | 0 [0–0] | 0 [0–0] | 33 [33–33] | 33 [33–33] | 0 [0–0] | 100 [100–100] |
| self-check | 100 [100–100] | 37 [27–47] | 13 [3–23] | 50 [44–56] | 50 [44–56] | 0 [0–0] | 71 [62–80] |
| pairwise | 100 [100–100] | 97 [90–100] | 93 [83–100] | 97 [93–100] | 97 [93–100] | 1 [0–1] | 3 [0–7] |
| the rule | 100 [100–100] | 100 [100–100] | 100 [100–100] | 100 [100–100] | 100 [100–100] | 0 [0–0] | 0 [0–0] |

Cases with liars, by route:

| strategy | exact, route self-check | exact, route pairwise | exact, route higher-order |
|---|---|---|---|
| name nobody | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| self-check | 100 [100–100] | 0 [0–0] | 0 [0–0] |
| pairwise | 100 [100–100] | 100 [100–100] | 50 [20–88] |
| the rule | 100 [100–100] | 100 [100–100] | 100 [100–100] |

Cases by route (liars: self-check / pairwise / higher-order): 1 liar: 11 / 16 / 3; 2 liars: 4 / 23 / 3
