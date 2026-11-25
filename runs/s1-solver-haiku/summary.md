# Run `s1-solver-haiku`

model `claude-haiku-5-5`, effort `medium`, arm `solver`, split `test` worlds 100000-100009, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 240; worlds: 10
- stop reasons: {'end_turn': 240}
- JSON parsed: 240/240
- input tokens per call: median 16720, max 314650
- output tokens per call (incl. thinking): median 6324, p90 11603, max 58241
- cost: total $1.5160, per call $0.00632

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | – | – |
| -1 | 98 [95–100] | 2 [0–5] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +1 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 99 [96–100] | 2 [0–8] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 3 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -3 | 99 [99–100] | 1 [0–2] | 0 [0–1] | 0 [0–1] |
| -1 | 99 [99–100] | 0 [0–0] | 1 [0–2] | 0 [0–0] |
| +0 | 100 [99–100] | 0 [0–0] | 1 [0–1] | 0 [0–0] |
| +1 | 99 [99–100] | 1 [0–2] | 1 [0–2] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 99 [99–100] | 0 [0–1] | 1 [0–2] | 0 [0–0] |
| width 3 | 99 [98–100] | 1 [0–2] | 1 [0–2] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 98 [94–100] | 100 [100–100] |
| width 2 | 98 [94–100] | 100 [100–100] |
| width 3 | 95 [89–100] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 99 [98–100] | 100 [100–100] | 98 [96–100] |
| plain | 100 [100–100] | 99 [98–100] | 95 [91–98] |

## Tool use by erasure width

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| width 1 | 98 [92–100] | 50 [39–61] | 96 [92–99] |
| width 2 | 96 [92–100] | 61 [49–74] | 94 [89–99] |
| width 3 | 100 [100–100] | 61 [49–72] | 92 [85–99] |

## Tool use by rendering

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| formal | 100 [100–100] | 81 [72–89] | 98 [95–99] |
| plain | 96 [90–100] | 34 [26–42] | 91 [83–98] |

- turns per item: median 2, max 8; tool calls with input errors: 12
- items with any error: 14; of these, last translation not exact: 14 (prediction 3 counts this share)

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 20}
- width 2: {'+0': 20}
- width 3: {'+0': 20}
