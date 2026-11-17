# Run `s1-haiku`

model `claude-haiku-5-5`, effort `medium`, arm `alone`, split `test` worlds 100000-100029, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 1432; worlds: 30
- stop reasons: {'end_turn': 1432}
- JSON parsed: 1432/1432
- input tokens per call: median 3423, max 7300
- output tokens per call (incl. thinking): median 4628, p90 8325, max 19651
- cost: total $2.1296, per call $0.00149

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 99 [98–100] | 1 [0–2] | – | – |
| -6 | 98 [96–99] | 2 [1–4] | – | – |
| -3 | 98 [96–100] | 2 [0–4] | – | – |
| -1 | 98 [97–100] | 2 [0–3] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +1 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +8 | 99 [98–100] | – | 1 [0–2] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [99–100] | 0 [0–0] | 0 [0–1] | 0 [0–0] |
| width 2 | 99 [98–100] | 2 [0–4] | 0 [0–0] | 0 [0–0] |
| width 3 | 99 [98–100] | 2 [1–5] | 0 [0–0] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 100 [99–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| -6 | 99 [98–100] | 2 [1–4] | 0 [0–1] | 0 [0–0] |
| -3 | 99 [99–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| -1 | 99 [99–100] | 1 [0–1] | 1 [0–1] | 0 [0–0] |
| +0 | 100 [99–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| +1 | 99 [99–100] | 2 [1–4] | 0 [0–0] | 0 [0–0] |
| +3 | 99 [99–100] | 2 [1–4] | 0 [0–0] | 0 [0–0] |
| +8 | 99 [98–100] | 3 [1–5] | 0 [0–0] | 0 [0–1] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [99–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |
| width 2 | 99 [99–100] | 2 [1–3] | 0 [0–1] | 0 [0–0] |
| width 3 | 99 [99–100] | 2 [1–3] | 0 [0–0] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 100 [99–100] | 100 [100–100] |
| width 2 | 99 [98–100] | 100 [100–100] |
| width 3 | 98 [96–99] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 99 [98–100] | 99 [99–100] | 98 [97–99] |
| plain | 99 [99–100] | 99 [99–100] | 99 [98–100] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 59, 'never': 1}
- width 2: {'+0': 60}
- width 3: {'+0': 60}
