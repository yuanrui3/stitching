# Run `s1-gemini-flash-lite`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `test` worlds 100000-100029, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 431; worlds: 10
- stop reasons: {'STOP': 431}
- JSON parsed: 431/431
- input tokens per call: median 1549, max 3657
- output tokens per call (incl. thinking): median 2710, p90 5038, max 7958
- cost: total $2.9019, per call $0.00673

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 27 [15–40] | 73 [60–85] | – | – |
| -6 | 20 [11–30] | 80 [70–89] | – | – |
| -3 | 19 [7–33] | 81 [67–93] | – | – |
| -1 | 24 [15–33] | 76 [67–85] | – | – |
| +0 | 44 [30–59] | – | 7 [0–15] | 48 [35–63] |
| +1 | 44 [33–57] | – | 2 [0–6] | 54 [41–65] |
| +3 | 46 [33–57] | – | 9 [4–15] | 44 [31–57] |
| +8 | 50 [37–63] | – | 4 [0–9] | 46 [31–61] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 46 [33–60] | 62 [47–74] | 3 [0–6] | 43 [26–61] |
| width 2 | 31 [20–44] | 82 [69–93] | 7 [3–11] | 50 [35–62] |
| width 3 | 26 [18–35] | 89 [83–94] | 7 [3–11] | 51 [38–65] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 62 [54–69] | 9 [4–16] | 49 [39–60] | 5 [3–8] |
| -6 | 56 [51–61] | 22 [14–30] | 47 [38–58] | 8 [5–10] |
| -3 | 55 [49–61] | 24 [11–38] | 50 [37–63] | 6 [3–10] |
| -1 | 54 [49–59] | 21 [13–28] | 51 [41–61] | 8 [5–11] |
| +0 | 53 [46–61] | 24 [15–36] | 47 [35–58] | 8 [5–11] |
| +1 | 55 [49–61] | 22 [17–28] | 49 [39–60] | 5 [2–9] |
| +3 | 59 [51–67] | 18 [9–29] | 41 [31–52] | 7 [4–10] |
| +8 | 56 [49–63] | 22 [8–39] | 42 [29–55] | 8 [4–13] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 66 [60–73] | 23 [17–29] | 28 [22–34] | 10 [7–13] |
| width 2 | 55 [48–66] | 24 [17–31] | 47 [32–59] | 6 [3–8] |
| width 3 | 47 [40–53] | 14 [9–22] | 67 [58–78] | 5 [3–6] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 37 [26–48] | 100 [100–100] |
| width 2 | 17 [4–35] | 100 [100–100] |
| width 3 | 5 [1–9] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 40 [33–49] | 64 [59–70] | 26 [17–38] |
| plain | 28 [22–35] | 49 [44–53] | 13 [9–17] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 5, '+1': 1, '+3': 4, '+8': 2, 'never': 8}
- width 2: {'+0': 3, '+8': 6, 'never': 9}
- width 3: {'+0': 2, '+3': 2, '+8': 2, 'never': 12}
