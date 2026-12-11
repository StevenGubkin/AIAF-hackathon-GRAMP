# Poset GRAM results: results/poset/seed_1_lore20

## Base model: held-out probe NLL (accuracy)

| profile | plant_attr | tool_attr | recipe_pair | recipe_plant | recipe_tool | recipe_none |
|---|---|---|---|---|---|---|
| none | 4.56 (0.00) | 6.47 (0.00) | 4.64 (0.00) | 3.94 (0.00) | 3.98 (0.00) | 4.96 (0.00) |
| A | 2.55 (0.03) | 6.50 (0.00) | 5.15 (0.00) | 4.34 (0.00) | 3.94 (0.00) | 4.92 (0.00) |
| B | 4.60 (0.00) | 2.22 (0.11) | 5.22 (0.00) | 3.95 (0.00) | 4.60 (0.00) | 5.00 (0.00) |
| AB | 2.55 (0.03) | 2.31 (0.14) | 5.18 (0.00) | 4.32 (0.00) | 4.53 (0.00) | 4.95 (0.00) |

## Grafts

Re-memorized: share of A's (B's) attribute knowledge C reproduces without A's (B's) information (0 = none, 1 = all). Survives: share of C's recipe knowledge left when C reads only the mean of A (B).

| C design | C width | C params | re-mem. A | re-mem. B | pair recipes: survives A / B | plant-only: survives A / B | tool-only: survives A / B | neither: survives A / B | pair recipe NLL, C on / off |
|---|---|---|---|---|---|---|---|---|---|
| add | 0.03125 | 528,896 | 0.03 | 0.03 | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | 0.57 / 5.18 |
| add | 0.1 | 1,578,496 | 0.03 | -0.01 | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | 0.19 / 5.18 |
| gate | 0.03125 | 723,456 | -0.02 | -0.01 | 0.11 / 0.16 | 0.08 / 0.26 | 0.21 / 0.14 | 0.23 / 0.37 | 0.09 / 5.18 |
| gate | 0.1 | 2,170,368 | -0.04 | -0.00 | 0.09 / 0.13 | 0.07 / 0.26 | 0.14 / 0.19 | 0.21 / 0.25 | 0.10 / 5.18 |
| sum | 0.03125 | 726,528 | -0.01 | 0.01 | 0.79 / 0.72 | 0.60 / 0.87 | 0.90 / 0.55 | 0.77 / 0.77 | 0.13 / 5.18 |
| sum | 0.1 | 2,171,392 | 0.03 | 0.01 | 0.85 / 0.79 | 0.63 / 0.92 | 0.95 / 0.60 | 0.83 / 0.81 | 0.05 / 5.18 |
