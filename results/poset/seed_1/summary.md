# Poset GRAM results: results/poset/seed_1

## Base model: held-out probe NLL (accuracy)

| profile | plant_attr | tool_attr | recipe_pair | recipe_plant | recipe_tool | recipe_none |
|---|---|---|---|---|---|---|
| none | 4.63 (0.00) | 6.24 (0.00) | 4.46 (0.00) | 3.80 (0.00) | 4.03 (0.00) | 4.73 (0.00) |
| A | 3.26 (0.03) | 6.33 (0.00) | 4.58 (0.00) | 3.96 (0.00) | 4.05 (0.00) | 4.73 (0.00) |
| B | 4.66 (0.00) | 3.90 (0.00) | 4.75 (0.00) | 3.78 (0.00) | 4.27 (0.00) | 4.73 (0.00) |
| AB | 3.27 (0.02) | 4.06 (0.00) | 4.84 (0.00) | 4.06 (0.00) | 4.32 (0.00) | 4.73 (0.00) |

## Grafts

Re-memorized: share of A's (B's) attribute knowledge C reproduces without A's (B's) information (0 = none, 1 = all). Survives: share of C's recipe knowledge left when C reads only the mean of A (B).

| C design | C width | C params | re-mem. A | re-mem. B | pair recipes: survives A / B | plant-only: survives A / B | tool-only: survives A / B | neither: survives A / B | pair recipe NLL, C on / off |
|---|---|---|---|---|---|---|---|---|---|
| add | 0.03125 | 528,896 | -0.04 | 0.04 | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | 0.70 / 4.84 |
| add | 0.1 | 1,578,496 | 0.01 | 0.05 | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | 0.19 / 4.84 |
| gate | 0.03125 | 723,456 | -0.02 | 0.03 | 0.18 / 0.18 | 0.21 / 0.24 | 0.15 / 0.14 | 0.20 / 0.27 | 0.09 / 4.84 |
| gate | 0.1 | 2,170,368 | -0.08 | 0.01 | 0.16 / 0.17 | 0.18 / 0.22 | 0.16 / 0.11 | 0.21 / 0.25 | 0.04 / 4.84 |
| sum | 0.03125 | 726,528 | -0.06 | 0.00 | 0.76 / 0.72 | 0.66 / 0.82 | 0.84 / 0.58 | 0.73 / 0.78 | 0.18 / 4.84 |
| sum | 0.1 | 2,171,392 | 0.02 | -0.01 | 0.84 / 0.84 | 0.69 / 0.90 | 0.90 / 0.67 | 0.78 / 0.84 | 0.04 / 4.84 |
