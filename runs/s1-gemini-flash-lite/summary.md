# Run `s1-gemini-flash-lite`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `test` worlds 100000-100029, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 1432; worlds: 30
- stop reasons: {'STOP': 1432}
- JSON parsed: 1432/1432
- input tokens per call: median 1470, max 4278
- output tokens per call (incl. thinking): median 2798, p90 5064, max 11043
- cost: total $10.0813, per call $0.00704

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 27 [20–35] | 73 [65–80] | – | – |
| -6 | 20 [14–25] | 80 [75–86] | – | – |
| -3 | 21 [15–27] | 79 [73–85] | – | – |
| -1 | 21 [16–26] | 79 [74–84] | – | – |
| +0 | 47 [39–56] | – | 8 [5–12] | 44 [37–52] |
| +1 | 46 [39–53] | – | 8 [4–12] | 46 [38–54] |
| +3 | 55 [48–61] | – | 9 [5–13] | 36 [30–43] |
| +8 | 54 [46–61] | – | 9 [6–13] | 37 [30–44] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 49 [42–55] | 62 [53–70] | 7 [3–11] | 35 [28–42] |
| width 2 | 32 [26–37] | 81 [75–87] | 10 [7–14] | 45 [36–55] |
| width 3 | 29 [25–33] | 90 [86–94] | 8 [5–12] | 43 [36–51] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 62 [59–66] | 11 [7–14] | 49 [44–54] | 5 [3–6] |
| -6 | 58 [55–60] | 19 [14–25] | 47 [43–52] | 7 [5–9] |
| -3 | 57 [54–60] | 19 [14–25] | 48 [42–54] | 7 [5–10] |
| -1 | 56 [53–59] | 20 [15–26] | 48 [43–54] | 7 [5–9] |
| +0 | 54 [50–57] | 28 [22–33] | 46 [40–52] | 8 [6–10] |
| +1 | 53 [50–56] | 22 [17–26] | 50 [45–56] | 7 [5–9] |
| +3 | 58 [54–62] | 21 [16–27] | 43 [37–49] | 7 [5–8] |
| +8 | 56 [53–59] | 19 [14–26] | 46 [40–52] | 6 [4–8] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 69 [66–72] | 18 [15–22] | 29 [26–33] | 8 [6–9] |
| width 2 | 54 [50–58] | 23 [19–28] | 50 [44–56] | 7 [5–8] |
| width 3 | 48 [45–51] | 17 [13–21] | 62 [56–68] | 6 [4–7] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 40 [34–47] | 100 [100–100] |
| width 2 | 12 [6–18] | 100 [100–100] |
| width 3 | 4 [2–6] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 42 [38–46] | 63 [61–65] | 23 [19–28] |
| plain | 31 [27–34] | 50 [48–52] | 14 [11–16] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 11, '+1': 5, '+3': 12, '+8': 10, 'never': 22}
- width 2: {'+0': 7, '+1': 3, '+3': 3, '+8': 17, 'never': 30}
- width 3: {'+0': 5, '+1': 7, '+3': 8, '+8': 9, 'never': 31}
