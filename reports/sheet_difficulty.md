# Hard sheet statements available in Stages 2 and 3

CPU only: `python scripts/sheet_difficulty.py`. A settled statement is *hard* if unit propagation cannot derive it, or derives it only after 4 or more rounds (`stitch/labels.py`). Gate 2 decision 4 would require at least 4 hard statements among each sheet's 8 settled ones.

| items | n | fewest hard settled atoms | median | items with at least 4 | hard among the current sheet's settled statements (mean) |
|---|---|---|---|---|---|
| Stage 3, test cases | 270 | 0 | 10 | 201 of 270 | 2.4 of 9.0 |
| Stage 2, 100 reports, point N | 30 | 677 | 1186 | 30 of 30 | 4.8 of 8.0 |
| Stage 2, 300 reports, point N | 30 | 569 | 2610 | 30 of 30 | 4.6 of 8.0 |
