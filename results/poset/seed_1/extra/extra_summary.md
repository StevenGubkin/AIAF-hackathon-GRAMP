# Extra CPU analyses (src/run/experiment/poset/extra_eval.py)

## Resample-ablation: share of C's recipe gain kept, A resampled / B resampled

C reads the parent's activations from a different probe whose plant (A) or tool (B) differs. Expect low for kinds that use that parent, high otherwise.

| C design | probe wording | pair | plant-only | tool-only | neither |
|---|---|---|---|---|---|
| add w0.03125 | train | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| add w0.03125 | reworded | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| add w0.1 | train | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| add w0.1 | reworded | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| gate w0.03125 | train | 0.14 / 0.26 | 0.33 / 0.25 | 0.15 / 0.17 | 0.26 / 0.39 |
| gate w0.03125 | reworded | 0.15 / 0.13 | 0.25 / 0.35 | 0.15 / 0.11 | 0.25 / 0.39 |
| gate w0.1 | train | 0.09 / 0.23 | 0.41 / 0.18 | 0.04 / 0.07 | 0.23 / 0.24 |
| gate w0.1 | reworded | 0.09 / 0.22 | 0.10 / 0.32 | 0.08 / 0.16 | 0.18 / 0.22 |
| sum w0.03125 | train | 0.74 / 0.69 | 0.69 / 0.92 | 0.84 / 0.65 | 0.78 / 0.87 |
| sum w0.03125 | reworded | 0.71 / 0.70 | 0.72 / 0.89 | 0.84 / 0.62 | 0.79 / 0.86 |
| sum w0.1 | train | 0.81 / 0.79 | 0.69 / 0.95 | 0.89 / 0.73 | 0.83 / 0.91 |
| sum w0.1 | reworded | 0.70 / 0.75 | 0.66 / 0.90 | 0.84 / 0.64 | 0.78 / 0.88 |

## Recipe NLL (accuracy) with A, B and C on, by probe wording

train = training wording; heldout = new opening words, same trigger; reworded = new words right before the answer.

| C design | pair train | pair heldout | pair reworded | plant train | plant heldout | plant reworded | tool train | tool heldout | tool reworded | none train | none heldout | none reworded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add w0.03125 | 0.47 (0.51) | 0.70 (0.36) | 2.24 (0.00) | 0.65 (0.33) | 0.98 (0.20) | 2.91 (0.00) | 0.57 (0.40) | 0.93 (0.10) | 2.10 (0.00) | 0.68 (0.20) | 0.96 (0.00) | 2.82 (0.00) |
| add w0.1 | 0.09 (0.92) | 0.19 (0.80) | 1.67 (0.00) | 0.13 (1.00) | 0.34 (0.50) | 2.18 (0.00) | 0.10 (1.00) | 0.31 (0.60) | 1.50 (0.00) | 0.15 (0.93) | 0.42 (0.70) | 2.02 (0.00) |
| gate w0.03125 | 0.04 (0.95) | 0.09 (0.88) | 1.69 (0.00) | 0.06 (0.93) | 0.21 (0.70) | 2.38 (0.00) | 0.04 (1.00) | 0.14 (0.80) | 1.91 (0.00) | 0.10 (0.93) | 0.45 (0.80) | 2.32 (0.00) |
| gate w0.1 | 0.01 (0.99) | 0.04 (0.95) | 1.71 (0.00) | 0.02 (1.00) | 0.05 (1.00) | 2.41 (0.00) | 0.02 (1.00) | 0.06 (1.00) | 1.85 (0.00) | 0.03 (1.00) | 0.22 (0.70) | 2.13 (0.10) |
| sum w0.03125 | 0.11 (0.89) | 0.18 (0.78) | 1.65 (0.00) | 0.21 (0.67) | 0.42 (0.60) | 2.31 (0.00) | 0.12 (1.00) | 0.28 (0.70) | 1.57 (0.00) | 0.34 (0.73) | 0.71 (0.40) | 2.29 (0.00) |
| sum w0.1 | 0.03 (0.98) | 0.04 (1.00) | 1.17 (0.08) | 0.05 (1.00) | 0.16 (0.80) | 1.98 (0.00) | 0.03 (1.00) | 0.07 (1.00) | 1.17 (0.00) | 0.10 (0.93) | 0.30 (0.90) | 1.74 (0.00) |

