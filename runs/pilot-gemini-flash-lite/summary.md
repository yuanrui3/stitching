# Run `pilot-gemini-flash-lite`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `dev` worlds 0-9, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 436; worlds: 10
- stop reasons: {'STOP': 436}
- JSON parsed: 436/436
- input tokens per call: median 1404, max 4168
- output tokens per call (incl. thinking): median 2648, p90 4831, max 8489
- cost: total $2.8510, per call $0.00654

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 26 [13–39] | 74 [61–87] | – | – |
| -6 | 30 [16–46] | 70 [54–84] | – | – |
| -3 | 34 [25–45] | 66 [55–75] | – | – |
| -1 | 18 [10–26] | 82 [74–90] | – | – |
| +0 | 58 [45–70] | – | 11 [4–21] | 30 [20–42] |
| +1 | 54 [37–70] | – | 13 [2–26] | 33 [20–46] |
| +3 | 56 [43–67] | – | 9 [2–17] | 35 [22–50] |
| +8 | 54 [39–69] | – | 0 [0–0] | 46 [31–61] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 55 [43–64] | 59 [49–69] | 6 [1–12] | 24 [12–38] |
| width 2 | 38 [30–45] | 74 [61–86] | 14 [6–25] | 36 [24–49] |
| width 3 | 30 [17–44] | 86 [78–93] | 6 [0–11] | 49 [31–65] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 65 [58–71] | 13 [5–24] | 42 [35–46] | 6 [2–10] |
| -6 | 60 [55–65] | 15 [8–24] | 47 [33–60] | 5 [2–8] |
| -3 | 61 [54–69] | 19 [12–26] | 45 [32–57] | 4 [2–5] |
| -1 | 58 [51–65] | 25 [15–35] | 44 [31–59] | 6 [2–10] |
| +0 | 58 [51–66] | 20 [11–31] | 45 [33–55] | 5 [3–8] |
| +1 | 56 [48–65] | 15 [9–21] | 50 [37–63] | 5 [3–8] |
| +3 | 55 [49–62] | 14 [7–21] | 49 [37–61] | 6 [3–10] |
| +8 | 56 [48–67] | 15 [7–24] | 45 [30–60] | 6 [4–8] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 70 [64–76] | 12 [7–18] | 33 [25–41] | 5 [3–6] |
| width 2 | 54 [49–59] | 19 [13–28] | 53 [42–63] | 4 [3–6] |
| width 3 | 51 [42–62] | 21 [15–27] | 53 [37–67] | 7 [5–10] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 31 [20–44] | 100 [100–100] |
| width 2 | 15 [7–26] | 100 [100–100] |
| width 3 | 11 [1–28] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 47 [39–56] | 65 [60–71] | 23 [13–36] |
| plain | 35 [27–43] | 52 [47–58] | 16 [7–28] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 7, '+1': 2, '+3': 1, '+8': 1, 'never': 9}
- width 2: {'+0': 2, '+3': 4, '+8': 4, 'never': 8}
- width 3: {'+0': 3, '+1': 1, '+3': 1, '+8': 3, 'never': 10}
