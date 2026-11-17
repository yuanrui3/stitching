# Run `pilot-opus-probe`

model `claude-opus-5-5`, effort `medium`, arm `alone`, split `dev` worlds 0, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 12; worlds: 1
- stop reasons: {'end_turn': 12}
- JSON parsed: 12/12
- input tokens per call: median 3904, max 4482
- output tokens per call (incl. thinking): median 897, p90 990, max 1222
- cost: total $0.4038, per call $0.03365

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +8 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 3 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| +0 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| +3 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| +8 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 3 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] |
| width 2 | 100 [100–100] | 100 [100–100] |
| width 3 | 100 [100–100] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| plain | 100 [100–100] | 100 [100–100] | 100 [100–100] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 1}
- width 2: {'+0': 1}
- width 3: {'+0': 1}
