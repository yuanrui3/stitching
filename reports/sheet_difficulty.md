# Hard sheet statements available in Stages 2 and 3

CPU only: `python scripts/sheet_difficulty.py`. A settled statement is *hard* if unit propagation cannot derive it, or derives it only after 4 or more rounds (`stitch/labels.py`). Gate 2 decision 4 (adopted 2026-12-18) gives each Stage 3 sheet up to 4 hard settled statements where the case has them (`stitch/sheets.py`, `scripts/harden_stage3_sheets.py`); the Stage 3 row describes the hardened sheets. Stage 2's sheets are unchanged.

| items | n | fewest hard settled atoms | median | items with at least 4 | hard among the current sheet's settled statements (mean) |
|---|---|---|---|---|---|
| Stage 3, test cases | 270 | 0 | 10 | 201 of 270 | 3.7 of 9.0 |
| Stage 2, 100 reports, point N | 30 | 677 | 1186 | 30 of 30 | 4.8 of 8.0 |
| Stage 2, 300 reports, point N | 30 | 569 | 2610 | 30 of 30 | 4.6 of 8.0 |
