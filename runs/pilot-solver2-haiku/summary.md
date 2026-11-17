# Run `pilot-solver2-haiku`

model `claude-haiku-5-5`, effort `medium`, arm `solver`, split `dev` worlds 0-2, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 13; worlds: 1
- stop reasons: {'end_turn': 13}
- JSON parsed: 13/13
- input tokens per call: median 19439, max 43282
- output tokens per call (incl. thinking): median 8038, p90 11190, max 17514
- cost: total $0.0785, per call $0.00604

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 3 | 100 [100–100] | 0 [0–0] | – | – |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| +0 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| +3 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |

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
| formal | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| plain | 100 [100–100] | 100 [100–100] | 100 [100–100] |

## Tool use by erasure width

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| width 1 | 67 [67–67] | 33 [33–33] | 100 [100–100] |
| width 2 | 100 [100–100] | 83 [83–83] | 100 [100–100] |
| width 3 | 100 [100–100] | 0 [0–0] | 100 [100–100] |

## Tool use by rendering

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| formal | 83 [83–83] | 67 [67–67] | 100 [100–100] |
| plain | 86 [86–86] | 43 [43–43] | 100 [100–100] |

- turns per item: median 2, max 3; tool calls with input errors: 0
- items with any error: 0; of these, last translation not exact: 0 (prediction 3 counts this share)

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 2}
- width 2: {'+0': 2}
- width 3: {'never': 1}
