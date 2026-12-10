#!/usr/bin/env bash
# Poset GRAM experiment (A -> C <- B) on one GPU:
#   data prep -> base (core + A + B) -> 6 C grafts (add/sum/gate x 2 widths) -> evaluation
#
# Usage (from the repo root):
#   pip install -r requirements-poset.txt
#   bash scripts/run_poset.sh
#
# Steps whose checkpoint already exists are skipped, so the script can be rerun.
# CPU smoke test (tiny model, a few steps; needs small shards in $DIR/stories):
#   PY=.venv/bin/python OUT=/tmp/smoke/run SKIP_PREP=1 \
#   DATA_DIRS="/tmp/smoke/stories src/data/garden_lore" \
#   BASE_ARGS="--size tiny --micro-batch 8 --lore-epochs 1 --max-steps 40" \
#   GRAFT_ARGS="--micro-batch 8 --lore-epochs 1 --max-steps 20" \
#   EVAL_ARGS="--micro-batch 8 --test-batches 2 --calib-batches 1" bash scripts/run_poset.sh
# Environment overrides:
#   PY          python executable                 (default: python)
#   OUT         results directory                 (default: results/poset/seed_1)
#   DATA_DIRS   data directories                  (default: src/data/stories src/data/garden_lore)
#   SKIP_PREP   1 = don't build Simple Stories shards
#   BASE_ARGS   extra args for the base phase     (e.g. --core-frac 0.3)
#   GRAFT_ARGS  extra args for each graft
#   EVAL_ARGS   extra args for evaluation
#   COMBINES    C designs to graft                (default: "add sum gate")
#   WIDTHS      C widths, fraction of mlp_dim     (default: "0.1 0.03125"; A and B use 0.1)
set -euo pipefail
cd "$(dirname "$0")/.."

PY=${PY:-python}
OUT=${OUT:-results/poset/seed_1}
DATA_DIRS=${DATA_DIRS:-"src/data/stories src/data/garden_lore"}
COMBINES=${COMBINES:-"add sum gate"}
WIDTHS=${WIDTHS:-"0.1 0.03125"}
BASE_ARGS=${BASE_ARGS:-}
GRAFT_ARGS=${GRAFT_ARGS:-}
EVAL_ARGS=${EVAL_ARGS:-}

log() { echo "[$(date +%H:%M:%S)] $*"; }
mkdir -p "$OUT/logs"

# ---- 1. data -------------------------------------------------------------
if [[ "${SKIP_PREP:-0}" != 1 && ! -f src/data/stories/gardens_train.bin ]]; then
  log "building Simple Stories shards (downloads ~1.7 GB)"
  $PY -m src.data.prep_stories --num_proc 16
fi
log "building garden lore shards"
$PY -m src.data.garden.stories
$PY -m src.data.garden.assemble

# ---- 2. base -------------------------------------------------------------
if [[ ! -f $OUT/base/checkpoint.pth ]]; then
  log "training base (core + A + B)"
  # shellcheck disable=SC2086
  $PY -m src.run.experiment.poset.train base --out "$OUT/base" --data-dirs $DATA_DIRS $BASE_ARGS \
    2>&1 | tee "$OUT/logs/base.log"
fi
if [[ ! -f $OUT/base/eval.json ]]; then
  log "evaluating base"
  # shellcheck disable=SC2086
  $PY -m src.run.experiment.poset.evaluate --ckpt "$OUT/base" --data-dirs $DATA_DIRS $EVAL_ARGS
fi

# ---- 3. grafts -----------------------------------------------------------
for combine in $COMBINES; do
  for w in $WIDTHS; do
    dir="$OUT/graft_${combine}_w${w}"
    if [[ ! -f $dir/checkpoint.pth ]]; then
      log "grafting C: combine=$combine width=$w"
      # shellcheck disable=SC2086
      $PY -m src.run.experiment.poset.train graft --base "$OUT/base" --combine "$combine" \
        --c-width "$w" --out "$dir" --data-dirs $DATA_DIRS $GRAFT_ARGS 2>&1 | tee "$OUT/logs/graft_${combine}_w${w}.log"
    fi
    if [[ ! -f $dir/eval.json ]]; then
      log "evaluating $dir"
      # shellcheck disable=SC2086
      $PY -m src.run.experiment.poset.evaluate --ckpt "$dir" --data-dirs $DATA_DIRS $EVAL_ARGS
    fi
  done
done

# ---- 4. summary ------------------------------------------------------------
$PY -m src.run.experiment.poset.summarize "$OUT"
log "done: $OUT"
