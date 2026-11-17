# Run `pilot-solver2-gemini54`

model `gemini-3.5-flash-lite`, effort `medium`, arm `solver`, split `dev` worlds 0-2, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 54; worlds: 3
- stop reasons: {'STOP': 54}
- JSON parsed: 54/54
- input tokens per call: median 9570, max 18228
- output tokens per call (incl. thinking): median 5376, p90 8882, max 11765
- cost: total $0.9549, per call $0.01768

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 100 [100–100] | 0 [0–0] | – | – |
| +0 | 94 [83–100] | – | 6 [0–17] | 0 [0–0] |
| +3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 3 | 94 [83–100] | 0 [0–0] | 8 [0–25] | 0 [0–0] |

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
| width 1 | 94 [83–100] | 100 [100–100] |
| width 2 | 100 [100–100] | 100 [100–100] |
| width 3 | 89 [67–100] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| plain | 96 [89–100] | 100 [100–100] | 89 [78–100] |

## Tool use by erasure width

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| width 1 | 100 [100–100] | 83 [83–83] | 94 [83–100] |
| width 2 | 100 [100–100] | 83 [50–100] | 100 [100–100] |
| width 3 | 100 [100–100] | 72 [33–100] | 89 [67–100] |

## Tool use by rendering

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| formal | 100 [100–100] | 89 [67–100] | 100 [100–100] |
| plain | 100 [100–100] | 70 [44–89] | 89 [78–100] |

- turns per item: median 2, max 3; tool calls with input errors: 1
- items with any error: 3; of these, last translation not exact: 3 (prediction 3 counts this share)

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 6}
- width 2: {'+0': 6}
- width 3: {'+0': 5, '+3': 1}
