# Run `s1-gemini-flash-lite`

model `gemini-3.5-flash-lite`, effort `medium`, arm `alone`, split `test` worlds 100000-100029, prompt `p1`. Cells: % [95% CI], CIs resample worlds.

## Calls and cost

- items answered: 1344; worlds: 29
- stop reasons: {'STOP': 1344}
- JSON parsed: 1344/1344
- input tokens per call: median 1455, max 4278
- output tokens per call (incl. thinking): median 2824, p90 5102, max 11043
- cost: total $9.5210, per call $0.00708

## Verdict by distance to the snap point

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| -12 | 27 [20–36] | 73 [64–80] | – | – |
| -6 | 21 [15–26] | 79 [74–85] | – | – |
| -3 | 21 [15–28] | 79 [72–85] | – | – |
| -1 | 21 [16–27] | 79 [73–84] | – | – |
| +0 | 48 [39–57] | – | 9 [5–13] | 43 [35–51] |
| +1 | 47 [41–54] | – | 7 [4–12] | 46 [38–53] |
| +3 | 55 [48–61] | – | 10 [5–14] | 36 [29–43] |
| +8 | 55 [48–63] | – | 8 [4–11] | 37 [29–45] |

## Verdict by erasure width

| group | verdict correct | over-claim (pre-snap) | under-claim (post-snap) | wrong name (post-snap) |
|---|---|---|---|---|
| width 1 | 49 [43–55] | 61 [52–70] | 7 [3–12] | 35 [28–42] |
| width 2 | 33 [27–39] | 83 [76–88] | 10 [6–14] | 42 [33–52] |
| width 3 | 29 [25–33] | 89 [85–93] | 9 [5–13] | 44 [36–52] |

## Certainty sheet by distance to the snap point

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| -12 | 63 [59–67] | 10 [7–14] | 49 [44–54] | 4 [3–6] |
| -6 | 58 [55–61] | 18 [13–24] | 48 [43–52] | 6 [5–9] |
| -3 | 57 [54–61] | 20 [14–26] | 47 [41–53] | 7 [5–10] |
| -1 | 56 [53–59] | 19 [14–25] | 49 [43–55] | 7 [5–9] |
| +0 | 54 [50–58] | 26 [21–31] | 47 [42–53] | 7 [5–9] |
| +1 | 53 [49–56] | 22 [18–27] | 50 [45–56] | 7 [5–9] |
| +3 | 58 [54–63] | 20 [15–26] | 43 [37–49] | 6 [5–8] |
| +8 | 56 [53–59] | 20 [15–27] | 46 [40–52] | 6 [4–8] |

## Certainty sheet by erasure width

| group | sheet correct | over-claim (open→settled) | under-claim (settled→open) | flip (C↔I) |
|---|---|---|---|---|
| width 1 | 69 [66–72] | 18 [14–22] | 29 [26–33] | 8 [6–9] |
| width 2 | 54 [50–58] | 23 [19–28] | 50 [44–56] | 7 [5–8] |
| width 3 | 48 [44–51] | 16 [12–20] | 62 [56–68] | 5 [4–7] |

## Account by erasure width

| group | account valid | account well-formed |
|---|---|---|
| width 1 | 40 [34–47] | 100 [100–100] |
| width 2 | 12 [7–19] | 100 [100–100] |
| width 3 | 4 [2–7] | 100 [100–100] |

## Everything by rendering

| group | verdict correct | sheet correct | account valid |
|---|---|---|---|
| formal | 42 [39–46] | 63 [61–66] | 23 [19–28] |
| plain | 32 [27–35] | 50 [48–53] | 15 [12–17] |

## Snap lag

Smallest ladder offset >= 0 from which every later verdict is correct (ladder 0, +1, +3, +8).

- width 1: {'+0': 12, '+1': 4, '+3': 11, '+8': 9, 'never': 22}
- width 2: {'+0': 7, '+1': 3, '+3': 3, '+8': 17, 'never': 26}
- width 3: {'+0': 4, '+1': 6, '+3': 9, '+8': 9, 'never': 28}
