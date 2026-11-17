# Run `pilot-solver-haiku`

model `claude-haiku-5-5`, effort `medium`, arm `solver`, split `dev` worlds 0-2, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 54; worlds: 3
- stop reasons: {'end_turn': 53, 'tool_use': 1}
- JSON parsed: 53/54
- input tokens per call: median 15242, max 135809
- output tokens per call (incl. thinking): median 6138, p90 13667, max 38162
- cost: total $0.3289, per call $0.00609

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -3 | 94 [83–100] | 6 [0–17] | – | – |
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| +3 | 89 [83–100] | – | 6 [0–17] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 94 [83–100] | 17 [0–50] | 0 [0–0] | 0 [0–0] |
| width 3 | 89 [83–100] | 0 [0–0] | 8 [0–25] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -3 | 100 [99–100] | 0 [0–0] | 1 [0–2] | 0 [0–0] |
| +0 | 97 [96–100] | 0 [0–0] | 4 [0–6] | 0 [0–0] |
| +3 | 93 [83–99] | 4 [0–12] | 1 [0–2] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 99 [97–100] | 4 [0–8] | 0 [0–0] | 0 [0–0] |
| width 3 | 91 [79–97] | 0 [0–0] | 5 [3–6] | 0 [0–0] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] |
| width 2 | 100 [100–100] | 100 [100–100] |
| width 3 | 72 [67–83] | 94 [83–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 100 [100–100] | 99 [97–100] | 96 [89–100] |
| plain | 89 [78–100] | 94 [87–98] | 85 [78–100] |

## Tool use by erasure width

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| width 1 | 72 [33–100] | 28 [17–33] | 100 [100–100] |
| width 2 | 78 [50–100] | 39 [17–83] | 89 [83–100] |
| width 3 | 100 [100–100] | 39 [33–50] | 67 [50–83] |

## Tool use by rendering

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| formal | 96 [89–100] | 56 [44–67] | 93 [89–100] |
| plain | 70 [33–100] | 15 [0–33] | 78 [67–89] |

- turns per item: median 2, max 6; tool calls with input errors: 3
- items with any error: 8; of these, last translation not exact: 7 (prediction 3 counts this share)

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 6}
- width 2: {'+0': 6}
- width 3: {'+0': 4, 'never': 2}
