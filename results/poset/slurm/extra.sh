#!/usr/bin/env bash
# Steven: CPU-only extra analyses on existing poset checkpoints (channel 2026-12-11_1716).
set -euo pipefail
B=/data/rockysison/retreat-2026/gramp; cd $B/repo
export HF_HUB_CACHE=/data/cache/huggingface/hub HF_HOME=/data/rockysison/hf PYTHONUNBUFFERED=1
echo "== $SLURM_JOB_NAME $SLURM_JOB_ID on $(hostname) at $(date "+%F %T %Z"), repo $(git rev-parse --short HEAD)"
$B/.venv/bin/python -m pytest -q tests/
for run in seed_1_lore20 seed_1; do
  $B/.venv/bin/python -u -m src.run.experiment.poset.extra_eval --device cpu --threads 16 \
    --ckpts results/poset/$run/graft_* --out results/poset/$run/extra
done
echo "== done at $(date "+%F %T %Z")"
