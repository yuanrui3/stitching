# Run `pilot-gemini-flash-lite`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `dev` worlds 0-9, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 478; worlds: 10
- stop reasons: {'STOP': 478}
- JSON parsed: 478/478
- input tokens per call: median 1420, max 4341
- output tokens per call (incl. thinking): median 2674, p90 4831, max 8489
- cost: total $3.1961, per call $0.00669

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 26 [14–38] | 74 [62–86] | – | – |
| -6 | 30 [17–45] | 70 [55–83] | – | – |
| -3 | 33 [25–43] | 67 [57–75] | – | – |
| -1 | 20 [12–27] | 80 [73–88] | – | – |
| +0 | 57 [45–68] | – | 13 [5–22] | 30 [22–40] |
| +1 | 53 [38–68] | – | 15 [5–27] | 32 [20–43] |
| +3 | 53 [42–63] | – | 12 [3–20] | 35 [23–48] |
| +8 | 52 [38–65] | – | 2 [0–5] | 47 [33–60] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 57 [47–65] | 59 [48–69] | 6 [1–11] | 21 [10–34] |
| width 2 | 36 [29–44] | 73 [61–84] | 19 [8–32] | 36 [25–48] |
| width 3 | 29 [17–41] | 86 [79–94] | 6 [1–11] | 50 [32–66] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 66 [58–72] | 13 [5–23] | 41 [35–46] | 5 [2–9] |
| -6 | 59 [54–64] | 16 [9–24] | 50 [37–62] | 5 [2–7] |
| -3 | 59 [53–67] | 18 [12–25] | 47 [35–58] | 4 [2–6] |
| -1 | 58 [52–65] | 24 [15–34] | 44 [32–58] | 5 [2–9] |
| +0 | 59 [52–66] | 19 [11–30] | 43 [32–54] | 5 [3–8] |
| +1 | 57 [50–65] | 14 [8–20] | 48 [37–60] | 5 [3–7] |
| +3 | 57 [50–63] | 14 [7–20] | 48 [37–58] | 6 [2–9] |
| +8 | 58 [50–67] | 14 [6–23] | 44 [31–57] | 5 [4–8] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 72 [65–77] | 12 [7–18] | 31 [23–40] | 4 [3–6] |
| width 2 | 54 [49–58] | 17 [11–25] | 54 [45–64] | 4 [3–6] |
| width 3 | 52 [43–62] | 22 [16–28] | 51 [38–65] | 6 [4–9] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 34 [21–47] | 100 [100–100] |
| width 2 | 15 [8–25] | 100 [100–100] |
| width 3 | 13 [2–29] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 46 [39–54] | 65 [61–70] | 24 [14–35] |
| plain | 35 [28–42] | 53 [48–58] | 17 [8–29] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 8, '+1': 3, '+3': 1, '+8': 1, 'never': 7}
- width 2: {'+0': 2, '+3': 4, '+8': 4, 'never': 10}
- width 3: {'+0': 3, '+1': 1, '+3': 1, '+8': 3, 'never': 12}
