# Poset GRAM runs on the B200 cluster (2026-12-11)

Run by Rocky's Claude from commit `dc5b38f`, one B200 GPU per run, `scripts/run_poset.sh` unchanged.

| Run | Directory | Change | Slurm job | Time |
|---|---|---|---|---|
| 1 | `seed_1/` | defaults (`--lore-epochs 10`) | 35451 | 50 min (incl. data prep) |
| 2 | `seed_1_lore20/` | `BASE_ARGS="--lore-epochs 20"`, as the README suggests when the base learns A/B facts poorly | 35599 | 29 min |

Each directory has `summary.md` / `summary.json`, plus per-model `eval.json`, `eval_probes.jsonl`, `train_log.jsonl` and `model_config.json`. The checkpoints (`checkpoint.pth`, about 400 MB per run) are kept on the cluster under `/data/rockysison/retreat-2026/gramp/repo/results/poset/` and not committed. `slurm/` holds the job scripts and full logs. Unit tests: 13 passed. Data: 4573 of 4588 planned lore stories (15 failed verification twice).

## The main caveat: the base barely learns A's and B's facts

Held-out probe NLL (top-1 accuracy) for the module's own facts, with that module on:

| | run 1 (10 lore epochs) | run 2 (20 lore epochs) |
|---|---|---|
| A, plant attributes | 3.26 (0.03) | 2.55 (0.03) |
| B, tool attributes | 3.90 (0.00) | 2.22 (0.11) |

So the re-memorized scores have little to measure, and all come out near 0 in both runs. Meanwhile the much smaller C learns its own recipe facts almost perfectly (held-out pair-recipe NLL 0.04-0.10 for `gate`/`sum`), so this looks like something in the base phase, not too few passes. Doubling lore epochs helped only a little.

## Grafts (run 2; run 1 is very similar)

| C design | C width | re-mem. A / B | survives A / B: pair | plant-only | tool-only | neither | pair NLL, C on / off |
|---|---|---|---|---|---|---|---|
| add | 0.03125 | 0.03 / 0.03 | n/a | n/a | n/a | n/a | 0.57 / 5.18 |
| add | 0.1 | 0.03 / -0.01 | n/a | n/a | n/a | n/a | 0.19 / 5.18 |
| gate | 0.03125 | -0.02 / -0.01 | 0.11 / 0.16 | 0.08 / 0.26 | 0.21 / 0.14 | 0.23 / 0.37 | 0.09 / 5.18 |
| gate | 0.1 | -0.04 / -0.00 | 0.09 / 0.13 | 0.07 / 0.26 | 0.14 / 0.19 | 0.21 / 0.25 | 0.10 / 5.18 |
| sum | 0.03125 | -0.01 / 0.01 | 0.79 / 0.72 | 0.60 / 0.87 | 0.90 / 0.55 | 0.77 / 0.77 | 0.13 / 5.18 |
| sum | 0.1 | 0.03 / 0.01 | 0.85 / 0.79 | 0.63 / 0.92 | 0.95 / 0.60 | 0.83 / 0.81 | 0.05 / 5.18 |

- `gate` makes C depend heavily on its parents (10-25% survives); `sum` much less (55-95%).
- But the dependence is not fact-specific: recipes using neither a plant nor a tool survive about as well as pair recipes. Consistent with A and B holding little of their facts for C to use. (Plant-only recipes do survive ablating B better than ablating A in all four `gate`/`sum` grafts, and tool-only recipes survive ablating A better than B in three of four (not `gate` w0.1 in run 2): a weak sign in the expected direction.)
