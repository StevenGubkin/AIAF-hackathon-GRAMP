# Poset GRAM: access control for partially ordered capabilities

This is a hackathon fork of the code for the ICML 2026 paper **"Modular Pretraining Enables Access Control"** ([modularpretraining.com](https://modularpretraining.com)). The paper's method, GRAM, puts each dual-use capability in its own module, so access is chosen by switching modules on and off. GRAM treats those capabilities as independent of each other.

This fork extends GRAM to capabilities that depend on each other, like security clearances arranged in a partial order rather than a single ladder. The minimal case studied here is **A → C ← B**: capability C requires both A and B. The allowed profiles are the down-sets {}, {A}, {B}, {A,B} and {A,B,C}.

## The poset experiment

### Idea

In plain GRAM, C would be another independent module added to the core MLP, so the dependency on A and B would exist only in the access policy, not in the weights. Here **C's MLP reads A's and B's hidden activations** (`src/model/poset.py`). There are three ways to combine them, compared in the experiment:

| `combine` | C's hidden activation | Effect |
|---|---|---|
| `add` | `gelu(W_C x)` | plain GRAM: C ignores A and B |
| `sum` | `gelu(W_C x + Σ_p U_p h_p)` | C adds in its parents' activations |
| `gate` | `gelu(W_C x) ⊙ Π_p RMSNorm(U_p h_p)` | C is zero unless both A and B are on |

C is also made **small relative to A and B**, so it has to reuse their knowledge instead of memorizing its own copy. The experiment sweeps C's width.

### Data

Each of A, B and C has a Simple Stories topic plus a set of invented facts ("lore") that cannot be known without training on it:

| Module | Topic | Lore |
|---|---|---|
| A | `gardens` | 16 invented plants, each with a bloom condition and a scent |
| B | `magical-objects` | 16 invented garden tools, each with a material and a giver |
| C | `fairy-tales` | planting recipes: 32 plant + tool, 5 plant only, 5 tool only, 5 with neither |

The lore stories were generated with Claude Haiku 5.5 from a seeded knowledge base, then checked by script. Each story has one of three levels: 1 (a bare statement of facts), 2 (a simple story stating them) and 3 (the facts used in a narrative). Every fact appears in 63 to 77 training stories. Fill-in-the-blank probes, with held-out wordings, measure whether the model knows each fact.

### Training

To keep compute small, there is **one base model and several C grafts**:

1. **Base:** train core, A and B with gradient routing, using the paper's Simple Stories settings (26M parameters). C is never active. Lore batches never update the core.
2. **Grafts:** load the base, add a fresh C (each `combine` mode × 2 widths), and train only C on C data. Core, A and B stay frozen.

### Evaluation

`evaluate.py` scores the probes and the test loss with different sets of modules switched on. It also uses **channel mean-ablation**: C reads the average of A's (or B's) activations instead of the real ones. In gate mode this keeps the gate open but removes everything token-specific coming from A. Two scores result:

- **Re-memorized A (B):** how much of A's (B's) attribute knowledge C reproduces without A's (B's) information. 0 means C stores none of it; 1 means C has copied it all.
- **Survives A (B):** how much of C's recipe knowledge remains when C reads only the average of A (B), for each recipe type. Recipes that use a plant should fail without A; tool-only and plant-free recipes should not.

### Running it

On a single GPU, from the repo root:

```bash
pip install -r requirements-poset.txt
bash scripts/run_poset.sh
```

The script builds the Simple Stories shards (about a 1.7 GB download), assembles the lore shards, trains the base, runs and evaluates the 6 grafts, and writes `results/poset/seed_1/summary.md`. Finished steps are skipped on rerun. The header of `scripts/run_poset.sh` lists the settings it accepts and a CPU smoke-test command.

Before trusting the graft results, check the base model's probe scores in `results/poset/seed_1/base/eval.json`. If A's and B's facts are poorly learned, rerun the base with more lore passes, for example `BASE_ARGS="--lore-epochs 20"`.

Unit tests:

```bash
python -m pytest tests/
```

### Regenerating the lore (optional)

The generated stories are committed, so this is only needed to change the dataset. Generation uses the Anthropic Batch API (about $1 in total). Authenticate with `ant auth login`, or set `ANTHROPIC_API_KEY`.

```bash
python -m src.data.garden.kb          # knowledge base -> kb.json
python -m src.data.garden.stories     # story specs and level-1 stories
python -m src.data.garden.generate submit
python -m src.data.garden.generate collect
python -m src.data.garden.probes      # probes.jsonl
python -m src.data.garden.assemble    # tokenized shards in src/data/garden_lore/
```

## Repository layout

```
scripts/run_poset.sh          Runs the whole poset experiment
src/
  data/
    prep_stories.py           Simple Stories -> one tokenized shard pair per topic
    garden/                   Lore dataset: knowledge base, story specs, generation, probes, assembly
    garden_lore/              Tokenized lore shards (built by assemble.py; not committed)
  model/
    moe.py                    GRAM auxiliary-module model (gradient-routed, no router)
    poset.py                  Poset GRAM model: child modules read their parents' activations
    base.py, lora.py          Dense Transformer and LoRA adapters from the original paper
  run/
    experiment/poset/         Poset runner: data, schedule, train, evaluate, summarize
    experiment/stories/       Original Simple Stories experiment
    main.py, train/, util/    Original multi-GPU staged pipeline
tests/test_poset.py           Unit tests for the poset model
analysis/stories/             Plotting for the original Simple Stories experiment
results/stories/              Original Simple Stories metrics
```

The poset runner is separate from `src/run/main.py`: the original pipeline requires CUDA and multi-GPU setup, and treats every data label as its own module, whereas here several data labels (topic and lore) map to one module.

---

# Original paper: Modular Pretraining Enables Access Control

Code, analysis, and results for the paper **“Modular Pretraining Enables Access Control”**, which introduces **GRAM** (Gradient-Routed Auxiliary Modules): a pre-training method that produces many capability profiles from a *single* training run.

> AI developers face a dual-use dilemma: a capability that helps one user can harm another. A gold standard for access control is to serve separately trained, data-filtered models with different capability profiles — but training and deploying many models is prohibitively expensive. GRAM augments the MLP blocks of a dense Transformer with small auxiliary modules and uses **gradient routing** to localize each dual-use capability into its own module. Ablating a module at inference removes its capability, approximating a model trained on filtered data, and the ablated model resists recovery under adversarial finetuning far better than post-hoc unlearning. Training cost is independent of the number of supported capability profiles — a **5× reduction over data filtering** in our 5-profile setting — and a Chinchilla-optimal scaling analysis from **50M to 5B parameters** shows GRAM closely tracks data filtering, with the gap on *removed* capabilities widening with scale.

### Method in one paragraph

Each GRAM layer contains one always-active **core MLP** (the same size as the baseline's MLP) and `N−1` small **auxiliary modules**, one per dual-use domain. During training, gradient routing controls which parameters are updated based on the data label of the batch — auxiliary batches always update their module and update the core with probability `p_as` (*auxiliary spread*); core batches always update the core and, with probability `p_cr` (*core robustness*), also activate a random auxiliary module so core performance stays robust to module ablation. There is **no learned router and no per-token routing**. At inference, a capability profile `S` is served by activating the core plus the modules `i ∈ S` and ablating the rest.

### Compute Ratio metric

Performance is reported as **compute ratio**: the fraction of baseline training compute needed to reach a given validation loss. For a model `M` and dataset `D_i`, `CR(M, D_i) = L_i^{-1}(loss(M, D_i)) / L_i^{-1}(loss(baseline, D_i))`, where `L_i` is the baseline's fitted power-law learning curve. `CR = 1` matches the baseline; higher is better on retained data, lower is better on forgotten data. *Elicited forget* re-measures forget CR after adversarial finetuning on a small forget sample.

### Running the original Simple Stories experiment

This fork keeps only the original Simple Stories experiment; the other experiments, methods and data-prep scripts from the paper were removed. It runs through the original multi-GPU pipeline:

```bash
python -m src.data.prep_stories
torchrun --nproc_per_node=8 -m src.run.experiment.stories.methods.run
```

Training is **preemption-safe**: on `SIGTERM` a checkpoint is saved and the run auto-resumes on requeue. `analysis/stories/` turns the metrics in `results/stories/` into the paper's figures.

### Data

Tokenized datasets are hosted on the HuggingFace Hub:

- [`AE-data/modular-pretraining`](https://huggingface.co/datasets/AE-data/modular-pretraining) — core + auxiliary tokenized shards for the web, code and papers experiments. It has no Simple Stories shards; build those with `src/data/prep_stories.py`.
- [`AE-data/dual-use-papers`](https://huggingface.co/datasets/AE-data/dual-use-papers) — the arXiv / Europe PMC / OSTI dual-use papers corpus (see the paper appendix for collection details).

All source documents were retrieved from open, no-login-required endpoints.

### Notes on this repository

- **Checkpoints and tokenized data are not included.** `*.pth`, `*.bin`, and `*.safetensors` are git-ignored (the lore shards are rebuilt from the committed stories by `assemble.py`); `results/` contains only lightweight metrics (losses, configs, evaluation outputs) needed to regenerate figures.
- Paths in some scripts reflect the original cluster layout and may need adapting to your environment.

## Citation

```bibtex
@inproceedings{roland2026modular,
  title     = {Modular Pretraining Enables Access Control},
  author    = {Roland, Ethan and Cubuktepe, Murat and Martinez, Erick and
               Servaes, Stijn and Pepper, Keenan and Vaiana, Mike and
               Schwerz de Lucena, Diogo and Rosenblatt, Judd and
               Foote, Addie and Anil, Cem and Cloud, Alex},
  booktitle = {International Conference on Machine Learning (ICML)},
  year      = {2026}
}
```

Work by [AE Studio](https://ae.studio), with collaborators at Anthropic. Paper, figures, and updates at [modularpretraining.com](https://modularpretraining.com).
