# Run `s1-gemini-high`

model `gemini-3.5-flash-lite`, effort `high`, arm `alone`, split `test` worlds 100000-100009, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 221; worlds: 10
- stop reasons: {'STOP': 221}
- JSON parsed: 221/221
- input tokens per call: median 1555, max 3457
- output tokens per call (incl. thinking): median 13955, p90 17952, max 24499
- cost: total $7.7967, per call $0.03528

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 71 [59–83] | 29 [17–41] | – | – |
| -1 | 71 [57–86] | 29 [14–43] | – | – |
| +0 | 91 [82–98] | – | 5 [0–11] | 4 [0–8] |
| +1 | 96 [88–100] | – | 2 [0–6] | 2 [0–6] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 96 [92–100] | 8 [0–15] | 0 [0–0] | 0 [0–0] |
| width 2 | 77 [62–91] | 39 [14–64] | 8 [0–23] | 0 [0–0] |
| width 3 | 73 [61–86] | 43 [24–60] | 3 [0–9] | 9 [0–21] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -3 | 89 [86–92] | 18 [10–26] | 6 [4–9] | 1 [0–2] |
| -1 | 88 [84–93] | 18 [7–28] | 9 [5–13] | 0 [0–1] |
| +0 | 90 [87–94] | 24 [15–33] | 3 [2–6] | 1 [0–2] |
| +1 | 90 [87–94] | 14 [6–21] | 8 [5–11] | 0 [0–1] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 97 [95–99] | 10 [5–16] | 0 [0–0] | 0 [0–0] |
| width 2 | 90 [85–95] | 22 [12–32] | 5 [2–10] | 0 [0–0] |
| width 3 | 81 [73–89] | 23 [7–38] | 16 [9–23] | 1 [0–3] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 97 [94–100] | 100 [100–100] |
| width 2 | 85 [78–92] | 100 [100–100] |
| width 3 | 70 [53–87] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 83 [72–91] | 90 [86–94] | 80 [67–92] |
| plain | 82 [75–88] | 89 [86–92] | 89 [86–93] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 20}
- width 2: {'+0': 17, 'never': 2}
- width 3: {'+0': 15, '+1': 2, 'never': 1}
