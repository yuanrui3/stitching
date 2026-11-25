# Run `s1-solver-gemini`

model `gemini-3.5-flash-lite`, effort `medium`, arm `solver`, split `test` worlds 100000-100009, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 240; worlds: 10
- stop reasons: {'STOP': 239, 'MALFORMED_FUNCTION_CALL': 1}
- JSON parsed: 240/240
- input tokens per call: median 9585, max 101271
- output tokens per call (incl. thinking): median 5134, p90 9674, max 35340
- cost: total $4.5407, per call $0.01892

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | – | – |
| -1 | 100 [100–100] | 0 [0–0] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +1 | 98 [95–100] | – | 2 [0–5] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 3 | 99 [96–100] | 0 [0–0] | 2 [0–8] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | 0 [0–1] | 0 [0–0] |
| -1 | 98 [96–100] | 0 [0–0] | 2 [0–6] | 0 [0–0] |
| +0 | 100 [100–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| +1 | 99 [99–100] | 0 [0–0] | 1 [0–2] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [99–100] | 0 [0–1] | 0 [0–0] | 0 [0–0] |
| width 3 | 98 [96–100] | 0 [0–0] | 2 [0–6] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 89 [81–95] | 100 [100–100] |
| width 2 | 96 [91–100] | 100 [100–100] |
| width 3 | 89 [74–99] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 99 [98–100] | 100 [99–100] | 98 [92–100] |
| plain | 100 [100–100] | 99 [98–100] | 85 [73–95] |

## Tool use by erasure width

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| width 1 | 100 [100–100] | 71 [59–82] | 89 [81–95] |
| width 2 | 100 [100–100] | 79 [66–90] | 95 [88–100] |
| width 3 | 100 [100–100] | 76 [60–89] | 89 [74–99] |

## Tool use by rendering

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| formal | 100 [100–100] | 92 [86–98] | 98 [92–100] |
| plain | 100 [100–100] | 58 [46–72] | 84 [72–95] |

- turns per item: median 2, max 7; tool calls with input errors: 14
- items with any error: 22; of these, last translation not exact: 22 (prediction 3 counts this share)

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 20}
- width 2: {'+0': 20}
- width 3: {'+0': 19, 'never': 1}
