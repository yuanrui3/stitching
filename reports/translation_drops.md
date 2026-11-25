# Which reports get lost in translation

CPU only: `python scripts/translation_drops.py`. With-solver runs on Stage 1 test items (10 worlds × 3 widths × offsets −3, −1, 0, +1 × 2 renderings). Each report is checked by meaning: it is *kept* if the model's fullest translation, with the world rules, implies it. A model constraint is *wrong* if the true reports do not imply it. A translation *preserves the answers* if, solved alone, it gives the same possible culprits and the same status for all 12 sheet statements as the true reports. Cells: % [95% CI], CIs resample worlds.

## Haiku 5.5

| rendering | items | reports kept | items with no report dropped | wrong constraints per item | translation preserves the answers | fully right |
|---|---|---|---|---|---|---|
| plain | 120 | 94 [89–98] | 85 [79–91] | 0.09 | 83 [73–92] | 91 [83–98] |
| formal | 120 | 100 [100–100] | 97 [94–99] | 0.04 | 98 [95–100] | 98 [95–99] |
| all | 240 | 97 [94–99] | 91 [88–94] | 0.07 | 90 [85–95] | 94 [91–97] |

**Reports kept, by kind and rendering**

| kind | plain | formal |
|---|---|---|
| alibi | 94 [90–98] (n=1017) | 100 [100–100] (n=1017) |
| sighting | 95 [90–99] (n=1717) | 100 [100–100] (n=1717) |
| movement | 94 [90–98] (n=992) | 100 [100–100] (n=992) |
| absence | 92 [82–98] (n=544) | 99 [97–100] (n=544) |

**Reports kept, by position in the report list**

| position | plain | formal |
|---|---|---|
| first third | 95 [90–99] | 100 [100–100] |
| middle third | 94 [89–98] | 100 [99–100] |
| last third | 94 [89–97] | 100 [100–100] |

**Fully right, by whether the translation preserves the answers**

| translation | items | fully right |
|---|---|---|
| preserves the answers | 217 | 99 [97–100] |
| changes some answer | 18 | 44 [25–67] |
| no tool call | 5 | 80 [0–100] |

## Gemini 3.5 Flash-Lite

| rendering | items | reports kept | items with no report dropped | wrong constraints per item | translation preserves the answers | fully right |
|---|---|---|---|---|---|---|
| plain | 120 | 99 [98–100] | 79 [69–88] | 0.32 | 94 [89–98] | 84 [72–95] |
| formal | 120 | 100 [100–100] | 97 [92–100] | 0.00 | 98 [92–100] | 98 [92–100] |
| all | 240 | 99 [99–100] | 88 [81–93] | 0.16 | 96 [92–98] | 91 [83–97] |

**Reports kept, by kind and rendering**

| kind | plain | formal |
|---|---|---|
| alibi | 100 [100–100] (n=1017) | 100 [100–100] (n=1017) |
| sighting | 100 [100–100] (n=1717) | 100 [100–100] (n=1717) |
| movement | 100 [100–100] (n=992) | 100 [99–100] (n=992) |
| absence | 91 [85–97] (n=544) | 100 [99–100] (n=544) |

**Reports kept, by position in the report list**

| position | plain | formal |
|---|---|---|
| first third | 99 [97–100] | 100 [100–100] |
| middle third | 99 [98–100] | 100 [100–100] |
| last third | 99 [98–100] | 100 [99–100] |

**Fully right, by whether the translation preserves the answers**

| translation | items | fully right |
|---|---|---|
| preserves the answers | 230 | 93 [89–97] |
| changes some answer | 10 | 30 [7–83] |
