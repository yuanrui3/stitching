# Run `pilot-haiku`

model `claude-haiku-5-5`, effort `medium`, arm `alone`, split `dev` worlds 0-9, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 478; worlds: 10
- stop reasons: {'end_turn': 478}
- JSON parsed: 478/478
- input tokens per call: median 3377, max 7215
- output tokens per call (incl. thinking): median 4686, p90 8782, max 26272
- cost: total $1.4637, per call $0.00306

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 100 [100–100] | 0 [0–0] | – | – |
| -6 | 100 [100–100] | 0 [0–0] | – | – |
| -3 | 100 [100–100] | 0 [0–0] | – | – |
| -1 | 97 [92–100] | 3 [0–8] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +1 | 98 [95–100] | – | 2 [0–5] | 0 [0–0] |
| +3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +8 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 99 [97–100] | 3 [0–6] | 0 [0–0] | 0 [0–0] |
| width 3 | 99 [98–100] | 0 [0–0] | 1 [0–4] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 99 [98–100] | 0 [0–1] | 1 [0–3] | 0 [0–0] |
| -6 | 100 [100–100] | 0 [0–1] | 0 [0–0] | 0 [0–0] |
| -3 | 99 [99–100] | 1 [0–3] | 0 [0–1] | 0 [0–1] |
| -1 | 99 [98–100] | 3 [0–7] | 0 [0–0] | 0 [0–0] |
| +0 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| +1 | 99 [98–100] | 3 [0–5] | 1 [0–2] | 0 [0–0] |
| +3 | 99 [98–100] | 1 [0–2] | 1 [0–2] | 0 [0–0] |
| +8 | 100 [100–100] | 1 [0–2] | 0 [0–0] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 1 [0–1] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [99–100] | 1 [0–3] | 0 [0–0] | 0 [0–0] |
| width 3 | 99 [98–99] | 2 [0–3] | 1 [0–1] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 98 [96–100] | 100 [100–100] |
| width 2 | 99 [97–100] | 100 [100–100] |
| width 3 | 98 [95–100] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 100 [99–100] | 99 [99–100] | 97 [95–100] |
| plain | 99 [98–100] | 100 [99–100] | 99 [97–100] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 20}
- width 2: {'+0': 20}
- width 3: {'+0': 19, '+3': 1}
