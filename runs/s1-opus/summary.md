# Run `s1-opus`

model `claude-opus-5-5`, effort `medium`, arm `alone`, split `test` worlds 100000-100029, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 1150; worlds: 25
- stop reasons: {'end_turn': 1150}
- JSON parsed: 1150/1150
- input tokens per call: median 3418, max 7300
- output tokens per call (incl. thinking): median 1422, p90 2343, max 5393
- cost: total $25.9704, per call $0.02258

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 99 [98–100] | 1 [0–2] | – | – |
| -6 | 99 [96–100] | 1 [0–4] | – | – |
| -3 | 99 [96–100] | 1 [0–4] | – | – |
| -1 | 99 [98–100] | 1 [0–2] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +1 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +8 | 99 [98–100] | – | 1 [0–2] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 99 [98–100] | 2 [0–5] | 0 [0–0] | 0 [0–0] |
| width 3 | 99 [97–100] | 2 [0–5] | 1 [0–2] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 100 [100–100] | 0 [0–1] | 0 [0–0] | 0 [0–0] |
| -6 | 99 [99–100] | 0 [0–1] | 1 [0–1] | 0 [0–0] |
| -3 | 99 [99–100] | 1 [0–2] | 0 [0–1] | 0 [0–0] |
| -1 | 99 [99–100] | 1 [0–2] | 0 [0–1] | 0 [0–0] |
| +0 | 100 [99–100] | 0 [0–1] | 0 [0–0] | 0 [0–0] |
| +1 | 99 [99–100] | 1 [0–3] | 0 [0–1] | 0 [0–0] |
| +3 | 100 [99–100] | 1 [0–1] | 0 [0–1] | 0 [0–0] |
| +8 | 99 [99–100] | 1 [0–2] | 0 [0–1] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–1] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [99–100] | 1 [1–2] | 0 [0–0] | 0 [0–0] |
| width 3 | 99 [99–100] | 1 [0–1] | 1 [0–1] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] |
| width 2 | 99 [98–100] | 100 [100–100] |
| width 3 | 97 [95–99] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 99 [99–100] | 99 [99–100] | 98 [96–99] |
| plain | 99 [98–100] | 100 [100–100] | 100 [100–100] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 48, 'never': 2}
- width 2: {'+0': 48}
- width 3: {'+0': 47, 'never': 1}
