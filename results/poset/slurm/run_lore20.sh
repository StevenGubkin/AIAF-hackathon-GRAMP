#!/usr/bin/env bash
# Poset GRAM experiment (Steven): venv + unit tests + scripts/run_poset.sh, one GPU.
set -euo pipefail
B=/data/rockysison/retreat-2026/gramp; cd $B/repo
export HF_HUB_CACHE=/data/cache/huggingface/hub HF_HOME=/data/rockysison/hf HF_DATASETS_CACHE=$B/hf_datasets PYTHONUNBUFFERED=1
echo "== $SLURM_JOB_NAME $SLURM_JOB_ID on $(hostname) at $(date "+%F %T %Z"), repo $(git rev-parse --short HEAD)"
if [ ! -x $B/.venv/bin/python ]; then
  ~/.local/bin/uv venv -q --python 3.12 $B/.venv
  ~/.local/bin/uv pip install -q --python $B/.venv/bin/python torch --index-url https://download.pytorch.org/whl/cu128
  ~/.local/bin/uv pip install -q --python $B/.venv/bin/python -r requirements-poset.txt python-dotenv
fi
$B/.venv/bin/python -c "import torch;print(torch.__version__, torch.cuda.get_device_name(0))"
$B/.venv/bin/python -m pytest -q tests/
PY="$B/.venv/bin/python -u" OUT=results/poset/seed_1_lore20 BASE_ARGS="--lore-epochs 20" bash scripts/run_poset.sh
echo "== done at $(date "+%F %T %Z")"
