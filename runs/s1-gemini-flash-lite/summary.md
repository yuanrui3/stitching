# Run `s1-gemini-flash-lite`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `test` worlds 100000-100029, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 892; worlds: 19
- stop reasons: {'STOP': 892}
- JSON parsed: 892/892
- input tokens per call: median 1442, max 3850
- output tokens per call (incl. thinking): median 2747, p90 4961, max 11043
- cost: total $6.0221, per call $0.00675

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 22 [15–29] | 78 [71–85] | – | – |
| -6 | 16 [10–22] | 84 [78–90] | – | – |
| -3 | 19 [11–27] | 81 [73–89] | – | – |
| -1 | 19 [12–25] | 81 [75–88] | – | – |
| +0 | 45 [33–58] | – | 8 [4–13] | 47 [35–58] |
| +1 | 46 [37–54] | – | 4 [2–8] | 50 [40–59] |
| +3 | 50 [43–56] | – | 12 [6–18] | 38 [31–46] |
| +8 | 52 [41–62] | – | 7 [3–12] | 41 [31–51] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 46 [38–54] | 64 [54–73] | 7 [1–13] | 38 [29–49] |
| width 2 | 27 [21–34] | 88 [81–93] | 8 [4–13] | 51 [42–61] |
| width 3 | 28 [23–33] | 92 [88–96] | 9 [4–15] | 43 [33–52] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 60 [56–65] | 11 [7–14] | 52 [46–58] | 5 [3–6] |
| -6 | 57 [53–61] | 21 [14–28] | 48 [41–54] | 7 [5–10] |
| -3 | 55 [52–59] | 23 [15–31] | 47 [40–55] | 9 [5–12] |
| -1 | 55 [51–59] | 17 [11–23] | 52 [44–59] | 7 [5–10] |
| +0 | 53 [49–58] | 25 [19–31] | 49 [42–55] | 7 [5–10] |
| +1 | 55 [51–58] | 24 [20–29] | 47 [40–54] | 7 [5–10] |
| +3 | 60 [55–64] | 19 [13–26] | 42 [35–49] | 6 [4–9] |
| +8 | 55 [51–60] | 18 [11–27] | 46 [38–54] | 7 [5–10] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 68 [64–72] | 19 [14–24] | 30 [26–34] | 8 [6–10] |
| width 2 | 53 [49–59] | 21 [17–27] | 51 [43–59] | 7 [5–9] |
| width 3 | 47 [44–51] | 18 [14–24] | 62 [56–69] | 6 [5–7] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 39 [33–46] | 100 [100–100] |
| width 2 | 11 [4–21] | 100 [100–100] |
| width 3 | 4 [2–7] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 40 [35–45] | 63 [60–66] | 22 [17–29] |
| plain | 27 [22–32] | 49 [47–52] | 14 [12–16] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 8, '+1': 2, '+3': 7, '+8': 6, 'never': 15}
- width 2: {'+0': 4, '+1': 1, '+8': 13, 'never': 20}
- width 3: {'+0': 3, '+1': 4, '+3': 5, '+8': 5, 'never': 21}
