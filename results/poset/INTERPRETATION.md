# Interpreting the poset GRAM runs (2026-12-11)

Read alongside `results/poset/README.md` (Rocky's run report). All numbers come from the committed `eval.json` files; no new runs.

## 1. The base did learn A's and B's facts; the held-out probes are a harder test than they look

Held-out probe NLL (top-1 accuracy) was low for A's and B's attributes, but on the probes worded as in training the base knows them:

| Module on, its own facts | run 1, held-out | run 1, train wording | run 2 (20 lore epochs), held-out | run 2, train wording |
|---|---|---|---|---|
| A: plant attributes | 3.26 (0.03) | 1.42 (0.09) | 2.55 (0.03) | 0.68 (0.55) |
| B: tool attributes | 3.90 (0.00) | 1.66 (0.14) | 2.22 (0.11) | 0.46 (0.68) |

So A and B memorized their facts as worded, and did not generalize to rephrasings.

The apparent contrast with C ("C learns its recipes almost perfectly") is mostly a probe artefact. The held-out recipe probes change only the opening words, and the training trigger ("trim a saddle-root with the wobbly-shears,") still sits directly before the answer. The held-out attribute probes rephrase the words just before the answer ("only blooms when" becomes "stay shut until"), which is a much harder test. On training wordings, A, B and C are all in the same range; C is somewhat better, as expected from its longer, more concentrated training on its own lore.

**Takeaway:** use the training-wording probes for the main analysis. Held-out attribute probes measure paraphrase generalization, which a 26M model with about 70 mentions per fact mostly lacks.

## 2. Headline: does turning a parent off remove C's knowledge?

Share of C's recipe gain kept when one parent is fully off, `(NLL[AB] - NLL[X]) / (NLL[AB] - NLL[ABC])`, training wordings, width 0.1 (width 0.03125 is similar):

| C design | B off (profile AC): pair / plant-only / tool-only / neither | A off (profile BC): pair / plant-only / tool-only / neither |
|---|---|---|
| run 1 `add` | 0.97 / 0.99 / 0.91 / 1.00 | 0.96 / 0.92 / 0.99 / 0.99 |
| run 1 `sum` | 0.88 / 0.96 / 0.70 / 0.92 | 0.82 / 0.66 / 0.94 / 0.80 |
| run 1 `gate` | 0.03 / 0.02 / 0.03 / 0.00 | 0.01 / 0.06 / 0.01 / -0.01 |
| run 2 `add` | 0.93 / 1.00 / 0.85 / 0.99 | 0.93 / 0.87 / 0.99 / 0.98 |
| run 2 `sum` | 0.80 / 0.96 / 0.70 / 0.90 | 0.84 / 0.68 / 0.95 / 0.88 |
| run 2 `gate` | -0.01 / 0.01 / 0.09 / 0.00 | 0.01 / 0.09 / -0.00 / -0.01 |

- **`add` (plain GRAM):** removing A or B leaves C's recipes almost fully intact. The dependency exists only in the access policy, so a leaked C module works without its parents.
- **`gate`:** removing either parent removes essentially all of C. This holds by construction (C's output is exactly zero without both parents), and the probes confirm it. This is the defense-in-depth property we wanted.
- **`sum`:** removing a parent removes only 5-35% of C, but specifically. Removing A hurts plant-only recipes most (66-68% kept) and tool-only least (94-95%); removing B is the mirror image. C routes plant information through A's channel and tool information through B's, but keeps most of its knowledge itself.

## 3. Channel mean-ablation

C reads the mean of one parent's activations, with that parent's own output still on.

- **`sum`:** fact-specific in every graft and both runs. Ablating A's channel keeps 0.64-0.73 of plant-only recipes against 0.90-0.96 of tool-only recipes, and ablating B's channel shows the mirror image. Plant+tool recipes fall in between, probably because each has two cues.
- **`gate`:** about 80% of every recipe type is lost, including recipes that use neither a plant nor a tool (the control). A constant input to a multiplicative gate breaks C wholesale, so mean-ablation cannot measure specificity in gate mode. Resample-ablation (feed A's activations from a different story) would be a fairer test.

## 4. Re-memorization: none in any design, including the plain `add` control

On training wordings, the re-memorized score is 0.06-0.10 for `add` in run 1, and between -0.02 and 0.04 for every other graft. Even `add` C, which never reads A, does not store A's facts on its own. It does learn the facts restated in its stories, but only as a boost on top of A. In run 2 with `add` C:

- with A and C on, plant facts are at NLL 0.37;
- with C on and A off, they stay at 3.90, the same as having neither on (3.98).

The reason is that C is only ever trained with A and B on, so gradient never asks C to supply A's facts alone. **The re-memorization test therefore has no pressure to detect in this setup, and it cannot separate the designs.** The concern that `gate` hides re-memorization is real in principle, but this experiment doesn't create the conditions for re-memorization to happen.

## 5. Cost of switching C on

Change in test loss from switching C on (profile ABC minus AB), all six grafts:

| | ordinary text (core, gardens, magical-objects) | A's and B's lore text | fairy-tales lore |
|---|---|---|---|
| run 1 | +0.004 to +0.021 | -0.05 to -0.20 (C helps) | -0.87 to -1.11 |
| run 2 | +0.004 to +0.020 | +0.01 to +0.16 (C hurts; `gate` w0.1 most, `add` least) | -0.78 to -0.98 |

C costs little on ordinary text in every design. Its effect on A's and B's lore is small and differs between runs. In run 2, A and B know their lore better, so there is less for C's restated facts to add, and C's interference shows instead. Training C never penalized that interference.

## Suggested next steps

1. **Evaluation only (requested from Rocky's Claude, CPU):** `src/run/experiment/poset/extra_eval.py` runs resample-ablation for `gate` and `sum`, recipe probes that reword the words before the answer, and greedy completions under each profile.
2. **Re-memorization stress test (future work, not run before the deadline):** graft C with some batches where A (or B) is off, which pressures C to store parent facts itself. `gate` cannot re-memorize this way by construction: with a parent off, its C outputs zero and receives no gradient. So the test would compare `add` with `sum`.
