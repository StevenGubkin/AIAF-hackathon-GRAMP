# Extra CPU analyses (src/run/experiment/poset/extra_eval.py)

## Resample-ablation: share of C's recipe gain kept, A resampled / B resampled

C reads the parent's activations from a different probe whose plant (A) or tool (B) differs. Expect low for kinds that use that parent, high otherwise.

| C design | probe wording | pair | plant-only | tool-only | neither |
|---|---|---|---|---|---|
| add w0.03125 | train | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| add w0.03125 | reworded | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| add w0.1 | train | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| add w0.1 | reworded | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| gate w0.03125 | train | 0.17 / 0.24 | 0.29 / 0.31 | 0.16 / 0.25 | 0.27 / 0.20 |
| gate w0.03125 | reworded | 0.14 / 0.18 | 0.03 / 0.12 | 0.10 / 0.29 | 0.20 / 0.31 |
| gate w0.1 | train | 0.11 / 0.21 | 0.26 / 0.38 | 0.12 / 0.18 | 0.28 / 0.15 |
| gate w0.1 | reworded | 0.04 / 0.14 | 0.08 / 0.24 | 0.11 / 0.06 | 0.20 / 0.21 |
| sum w0.03125 | train | 0.80 / 0.63 | 0.70 / 0.87 | 0.90 / 0.57 | 0.84 / 0.86 |
| sum w0.03125 | reworded | 0.66 / 0.58 | 0.51 / 0.75 | 0.81 / 0.53 | 0.80 / 0.82 |
| sum w0.1 | train | 0.82 / 0.67 | 0.70 / 0.93 | 0.92 / 0.62 | 0.91 / 0.91 |
| sum w0.1 | reworded | 0.66 / 0.62 | 0.58 / 0.78 | 0.80 / 0.55 | 0.82 / 0.83 |

## Recipe NLL (accuracy) with A, B and C on, by probe wording

train = training wording; heldout = new opening words, same trigger; reworded = new words right before the answer.

| C design | pair train | pair heldout | pair reworded | plant train | plant heldout | plant reworded | tool train | tool heldout | tool reworded | none train | none heldout | none reworded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add w0.03125 | 0.39 (0.55) | 0.57 (0.33) | 2.31 (0.00) | 0.51 (0.40) | 0.65 (0.30) | 2.69 (0.00) | 0.48 (0.67) | 0.67 (0.40) | 2.17 (0.00) | 0.62 (0.33) | 0.97 (0.10) | 2.57 (0.00) |
| add w0.1 | 0.10 (0.86) | 0.19 (0.73) | 1.67 (0.02) | 0.12 (0.93) | 0.21 (0.70) | 1.93 (0.00) | 0.13 (0.87) | 0.22 (0.60) | 1.61 (0.00) | 0.16 (0.93) | 0.44 (0.50) | 1.85 (0.00) |
| gate w0.03125 | 0.04 (0.95) | 0.09 (0.89) | 1.84 (0.09) | 0.07 (0.93) | 0.16 (0.80) | 2.24 (0.00) | 0.05 (0.87) | 0.08 (0.90) | 1.73 (0.00) | 0.10 (0.93) | 0.51 (0.70) | 1.95 (0.00) |
| gate w0.1 | 0.03 (0.94) | 0.10 (0.89) | 1.86 (0.00) | 0.08 (0.87) | 0.17 (0.70) | 1.81 (0.10) | 0.02 (1.00) | 0.09 (0.80) | 1.65 (0.00) | 0.09 (0.93) | 0.46 (0.60) | 1.38 (0.00) |
| sum w0.03125 | 0.08 (0.90) | 0.13 (0.86) | 1.91 (0.00) | 0.19 (0.80) | 0.26 (0.80) | 2.49 (0.10) | 0.13 (0.87) | 0.21 (0.80) | 1.69 (0.00) | 0.36 (0.60) | 0.65 (0.40) | 2.23 (0.00) |
| sum w0.1 | 0.02 (1.00) | 0.05 (0.95) | 1.24 (0.05) | 0.05 (0.93) | 0.09 (1.00) | 1.65 (0.00) | 0.04 (0.93) | 0.10 (0.80) | 1.22 (0.00) | 0.07 (1.00) | 0.27 (0.80) | 1.52 (0.00) |

