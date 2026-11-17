# Run `pilot-solver2-gemini`

model `gemini-3.5-flash-lite`, effort `medium`, arm `solver`, split `dev` worlds 0, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 3; worlds: 1
- stop reasons: {'STOP': 3}
- JSON parsed: 3/3
- input tokens per call: median 10605, max 16070
- output tokens per call (incl. thinking): median 5882, p90 5882, max 10757
- cost: total $0.0652, per call $0.02174

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| +0 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| width 3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| +0 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 100 [100–100] | 0 [0–0] | 0 [0–0] | 0 [0–0] |
| width 2 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |
| width 3 | 100 [100–100] | – | 0 [0–0] | 0 [0–0] |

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

## Tool use by erasure width

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| width 1 | 100 [100–100] | 100 [100–100] | 100 [100–100] |
| width 2 | 100 [100–100] | 0 [0–0] | 100 [100–100] |
| width 3 | 100 [100–100] | 0 [0–0] | 100 [100–100] |

## Tool use by rendering

| group | used the tool | last translation exact | item fully right |
|---|---|---|---|
| plain | 100 [100–100] | 33 [33–33] | 100 [100–100] |

- turns per item: median 2, max 2; tool calls with input errors: 0
- items with any error: 0; of these, last translation not exact: 0 (prediction 3 counts this share)

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 1}
- width 2: {'+0': 1}
- width 3: {'+0': 1}
