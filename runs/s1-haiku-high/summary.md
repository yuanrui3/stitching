# Run `s1-haiku-high`

model `claude-haiku-5-5`, effort `high`, arm `alone`, split `test` worlds 100000-100009, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 240; worlds: 10
- stop reasons: {'end_turn': 240}
- JSON parsed: 240/240
- input tokens per call: median 3506, max 6300
- output tokens per call (incl. thinking): median 5552, p90 9645, max 16646
- cost: total $0.4114, per call $0.00171

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 98 [95–100] | 2 [0–5] | – | – |
| -1 | 97 [92–100] | 3 [0–8] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +1 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 99 [96–100] | 2 [0–8] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 3 | 98 [94–100] | 5 [0–12] | 0 [0–0] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–1] | 0 [0–0] | 0 [0–0] |
| -1 | 99 [97–100] | 3 [0–7] | 0 [0–0] | 0 [0–1] |
| +0 | 100 [100–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| +1 | 100 [99–100] | 2 [0–3] | 0 [0–0] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [99–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [99–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| width 3 | 99 [98–100] | 2 [0–6] | 0 [0–0] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] |
| width 2 | 100 [100–100] | 100 [100–100] |
| width 3 | 100 [100–100] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 98 [96–100] | 99 [99–100] | 100 [100–100] |
| plain | 99 [98–100] | 100 [100–100] | 100 [100–100] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 20}
- width 2: {'+0': 20}
- width 3: {'+0': 20}
